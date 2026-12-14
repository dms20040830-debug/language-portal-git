/**
 * Правила валидации заявки. Модуль не зависит от DOM и используется
 * и в браузере (site/js/booking.js), и на сервере (server/app.mjs).
 */

import { COURSES } from './catalog.js';

const CYRILLIC_ONLY = /^[А-Яа-яЁё ]+$/u;
const CYRILLIC_WORD = /^[А-Яа-яЁё]{2,}$/u;
const PHONE_FORMAT = /^\+7\(\d{3}\)-\d{3}-\d{2}-\d{2}$/;
// Практичный формат email: знак @, домен с точкой и корректные метки домена.
const EMAIL_FORMAT =
  /^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$/;

export const FULL_NAME_MAX_LENGTH = 120;
export const EMAIL_MAX_LENGTH = 254;

export function normalizeFullName(value) {
  return String(value ?? '')
    .replace(/[\u00a0\t\r\n]+/g, ' ')
    .replace(/ {2,}/g, ' ')
    .trim();
}

export function validateFullName(rawValue) {
  const value = normalizeFullName(rawValue);
  if (!value) {
    return { value, error: 'Введите ФИО.' };
  }
  if (value.length > FULL_NAME_MAX_LENGTH) {
    return { value, error: `ФИО не должно быть длиннее ${FULL_NAME_MAX_LENGTH} символов.` };
  }
  if (!CYRILLIC_ONLY.test(value)) {
    return { value, error: 'ФИО может содержать только кириллицу и пробелы.' };
  }
  const words = value.split(' ');
  if (words.length < 2) {
    return { value, error: 'Укажите фамилию и имя — минимум два слова.' };
  }
  if (words.some((word) => !CYRILLIC_WORD.test(word))) {
    return { value, error: 'Каждое слово ФИО должно содержать минимум две буквы.' };
  }
  return { value, error: '' };
}

/**
 * Приводит ввод к маске +7(XXX)-XXX-XX-XX по мере набора.
 * Возвращает пустую строку для пустого значения.
 */
export function formatPhone(rawValue) {
  let digits = String(rawValue ?? '').replace(/\D/g, '');
  if (!digits) {
    return '';
  }
  if (digits[0] === '8') {
    digits = `7${digits.slice(1)}`;
  }
  if (digits[0] !== '7') {
    digits = `7${digits}`;
  }
  digits = digits.slice(0, 11);

  const national = digits.slice(1);
  let result = `+7(${national.slice(0, 3)}`;
  if (national.length >= 3) {
    result += ')';
  }
  if (national.length > 3) {
    result += `-${national.slice(3, 6)}`;
  }
  if (national.length > 6) {
    result += `-${national.slice(6, 8)}`;
  }
  if (national.length > 8) {
    result += `-${national.slice(8, 10)}`;
  }
  return result;
}

export function validatePhone(rawValue) {
  const value = String(rawValue ?? '').trim();
  if (!value) {
    return { value, error: 'Введите номер телефона.' };
  }
  if (!PHONE_FORMAT.test(value)) {
    return { value, error: 'Введите телефон в формате +7(XXX)-XXX-XX-XX.' };
  }
  return { value, error: '' };
}

export function validateEmail(rawValue) {
  const value = String(rawValue ?? '').trim().toLowerCase();
  if (!value) {
    return { value, error: 'Введите адрес электронной почты.' };
  }
  if (value.length > EMAIL_MAX_LENGTH) {
    return { value, error: 'Адрес электронной почты слишком длинный.' };
  }
  if (!EMAIL_FORMAT.test(value)) {
    return { value, error: 'Введите email в формате name@example.ru.' };
  }
  return { value, error: '' };
}

export function validateCourse(rawValue) {
  const value = String(rawValue ?? '').trim();
  if (!value) {
    return { value, error: 'Выберите курс.' };
  }
  if (!COURSES.some((course) => course.slug === value)) {
    return { value, error: 'Выберите курс из списка.' };
  }
  return { value, error: '' };
}

export function validateConsent(rawValue) {
  const value = rawValue === true || rawValue === 'true' || rawValue === 'on' || rawValue === 1;
  if (!value) {
    return { value: false, error: 'Необходимо согласие на обработку персональных данных.' };
  }
  return { value: true, error: '' };
}

/**
 * Проверяет всю заявку. Возвращает нормализованные данные и ошибки по полям.
 */
export function validateApplication(payload = {}) {
  const name = validateFullName(payload.fullName);
  const phone = validatePhone(payload.phone);
  const email = validateEmail(payload.email);
  const course = validateCourse(payload.course);
  const consent = validateConsent(payload.consent);

  const errors = {};
  if (name.error) errors.fullName = name.error;
  if (phone.error) errors.phone = phone.error;
  if (email.error) errors.email = email.error;
  if (course.error) errors.course = course.error;
  if (consent.error) errors.consent = consent.error;

  return {
    valid: Object.keys(errors).length === 0,
    errors,
    data: {
      fullName: name.value,
      phone: phone.value,
      email: email.value,
      course: course.value,
      consent: consent.value,
    },
  };
}
