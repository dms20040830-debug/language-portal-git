import { formatPhone, validateApplication } from './validation.js';

const form = document.querySelector('#booking-form');
const formCard = document.querySelector('[data-form-card]');
const successCard = document.querySelector('[data-success-card]');
const successNumber = document.querySelector('[data-application-number]');
const summaryBox = document.querySelector('[data-form-summary]');
const submitButton = form?.querySelector('[data-submit-button]');
const submitLabel = form?.querySelector('[data-submit-label]');
const spinner = form?.querySelector('[data-submit-spinner]');
const restartButton = document.querySelector('[data-booking-restart]');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

const fields = {
  fullName: {
    control: form?.querySelector('#fullName'),
    wrapper: form?.querySelector('[data-field="fullName"]'),
    error: form?.querySelector('[data-error-for="fullName"]'),
  },
  phone: {
    control: form?.querySelector('#phone'),
    wrapper: form?.querySelector('[data-field="phone"]'),
    error: form?.querySelector('[data-error-for="phone"]'),
  },
  email: {
    control: form?.querySelector('#email'),
    wrapper: form?.querySelector('[data-field="email"]'),
    error: form?.querySelector('[data-error-for="email"]'),
  },
  course: {
    control: form?.querySelector('#course'),
    wrapper: form?.querySelector('[data-field="course"]'),
    error: form?.querySelector('[data-error-for="course"]'),
  },
  consent: {
    control: form?.querySelector('#consent'),
    wrapper: form?.querySelector('[data-field="consent"]'),
    error: form?.querySelector('[data-error-for="consent"]'),
  },
};

if (form) {
  let submitting = false;
  let submittedOnce = false;
  let touched = new Set();

  function previewPayload() {
    return {
      fullName: fields.fullName.control?.value ?? '',
      phone: fields.phone.control?.value ?? '',
      email: fields.email.control?.value ?? '',
      course: fields.course.control?.value ?? '',
      consent: Boolean(fields.consent.control?.checked),
    };
  }

  function collectPayload() {
    const payload = previewPayload();
    if (fields.phone.control) payload.phone = formatPhone(payload.phone);
    return payload;
  }

  function setFieldError(name, message) {
    const field = fields[name];
    if (!field) return;
    field.wrapper?.classList.toggle('is-invalid', Boolean(message));
    if (field.error) {
      field.error.textContent = message;
      field.error.hidden = !message;
    }
    field.control?.setAttribute('aria-invalid', message ? 'true' : 'false');
  }

  function validateField(name) {
    const result = validateApplication(collectPayload());
    const message = result.errors[name] || '';
    setFieldError(name, message);
    return message;
  }

  function showSummary(message) {
    if (!summaryBox) return;
    summaryBox.textContent = message;
    summaryBox.hidden = !message;
  }

  function focusFirstInvalid(errors) {
    const order = ['fullName', 'phone', 'email', 'course', 'consent'];
    const first = order.find((name) => errors[name]);
    if (first) fields[first]?.control?.focus();
  }

  function showErrors(errors) {
    for (const field of ['fullName', 'phone', 'email', 'course', 'consent']) {
      setFieldError(field, errors[field] || '');
    }
    showSummary('Проверьте выделенные поля — в них есть ошибки.');
    focusFirstInvalid(errors);
  }

  function updateTouchedField(name, { force = false } = {}) {
    const field = fields[name];
    if (!field?.control) return;
    if (!force && !touched.has(name) && !submittedOnce) return;
    const result = validateApplication(collectPayload());
    setFieldError(name, result.errors[name] || '');
  }

  // Маска телефона. При удалении не переформатируем сразу, чтобы можно было
  // удалять разделители и цифры; маска применится при следующем вводе или blur.
  if (fields.phone.control) {
    fields.phone.control.addEventListener('focus', () => {
      if (!fields.phone.control.value) fields.phone.control.value = '+7(';
    });
    fields.phone.control.addEventListener('paste', (event) => {
      const text = event.clipboardData?.getData('text') ?? '';
      if (!text) return;
      event.preventDefault();
      fields.phone.control.value = formatPhone(text);
      updateTouchedField('phone');
    });
    fields.phone.control.addEventListener('input', (event) => {
      if (!event.inputType?.startsWith('delete')) {
        fields.phone.control.value = formatPhone(fields.phone.control.value);
      }
      updateTouchedField('phone');
    });
    fields.phone.control.addEventListener('blur', () => {
      const value = fields.phone.control.value;
      if (!value || value === '+7(') {
        fields.phone.control.value = '';
        if (submittedOnce) validateField('phone');
        return;
      }
      fields.phone.control.value = formatPhone(value);
      touched.add('phone');
      validateField('phone');
    });
  }

  for (const name of ['fullName', 'email']) {
    const control = fields[name].control;
    if (!control) continue;
    control.addEventListener('input', () => updateTouchedField(name));
    control.addEventListener('blur', () => {
      touched.add(name);
      validateField(name);
    });
  }

  if (fields.course.control) {
    fields.course.control.addEventListener('change', () => {
      touched.add('course');
      validateField('course');
    });
  }

  if (fields.consent.control) {
    fields.consent.control.addEventListener('change', () => {
      touched.add('consent');
      validateField('consent');
    });
  }

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (submitting) return;

    submittedOnce = true;
    const payload = collectPayload();
    const validation = validateApplication(payload);

    if (!validation.valid) {
      showErrors(validation.errors);
      return;
    }

    // После успешной проверки показываем пользователю нормализованные значения.
    fields.fullName.control.value = validation.data.fullName;
    fields.email.control.value = validation.data.email;
    fields.phone.control.value = validation.data.phone;

    setSubmitting(true);
    showSummary('');

    try {
      const controller = new AbortController();
      const timeout = window.setTimeout(() => controller.abort(), 15000);
      const response = await fetch('/api/applications', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(validation.data),
        signal: controller.signal,
      });
      window.clearTimeout(timeout);

      let body = null;
      try {
        body = await response.json();
      } catch {
        body = null;
      }

      if (!response.ok) {
        if (response.status === 422 && body?.errors) {
          showErrors(body.errors);
          return;
        }
        throw new Error(body?.message || 'REQUEST_FAILED');
      }

      if (!body?.application?.publicId) {
        throw new Error('INVALID_RESPONSE');
      }

      showSuccess(body.application);
    } catch (error) {
      const aborted = error?.name === 'AbortError';
      showSummary(
        aborted
          ? 'Сервер долго не отвечает. Проверьте соединение и попробуйте ещё раз.'
          : 'Не удалось отправить заявку. Проверьте соединение и попробуйте ещё раз или позвоните нам.',
      );
    } finally {
      setSubmitting(false);
    }
  });

  function setSubmitting(state) {
    submitting = state;
    if (submitButton) {
      submitButton.disabled = state;
      submitButton.classList.toggle('is-loading', state);
      submitButton.setAttribute('aria-busy', state ? 'true' : 'false');
    }
    if (submitLabel) submitLabel.textContent = state ? 'Отправляем…' : 'Записаться';
    if (spinner) spinner.hidden = !state;
  }

  function showSuccess(application) {
    if (!formCard || !successCard) return;
    if (successNumber) successNumber.textContent = application.publicId;
    formCard.hidden = true;
    successCard.hidden = false;
    successCard.focus({ preventScroll: true });
    successCard.scrollIntoView({ behavior: reducedMotion.matches ? 'auto' : 'smooth', block: 'center' });
  }

  restartButton?.addEventListener('click', () => {
    if (!formCard || !successCard) return;
    form.reset();
    submittedOnce = false;
    touched = new Set();
    for (const name of Object.keys(fields)) setFieldError(name, '');
    showSummary('');
    successCard.hidden = true;
    formCard.hidden = false;
    if (fields.fullName.control) {
      fields.fullName.control.focus();
      formCard.scrollIntoView({ behavior: reducedMotion.matches ? 'auto' : 'smooth', block: 'start' });
    }
  });

  // Предзаполняем курс, если пользователь пришёл из калькулятора или карточки курса.
  const queryCourse = new URLSearchParams(window.location.search).get('course');
  if (queryCourse && fields.course.control) {
    const hasOption = [...fields.course.control.options].some((option) => option.value === queryCourse);
    if (hasOption) fields.course.control.value = queryCourse;
  }
}
