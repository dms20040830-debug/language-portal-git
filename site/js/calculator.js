import {
  COURSES,
  LESSONS_DEFAULT,
  LESSONS_MAX,
  LESSONS_MIN,
  PRICES,
  TARIFFS,
} from './catalog.js';
import { calculatePrice, formatRub } from './pricing.js';

const form = document.querySelector('#calculator-form');

if (form) {
  const summary = document.querySelector('[data-calc-summary]');
  const totalOutput = document.querySelector('[data-calc-total]');
  const perLessonOutput = document.querySelector('[data-calc-per-lesson]');
  const courseOutput = document.querySelector('[data-calc-course-name]');
  const tariffOutput = document.querySelector('[data-calc-tariff-name]');
  const durationOutput = document.querySelector('[data-calc-duration-name]');
  const lessonsOutput = document.querySelector('[data-calc-lessons-name]');
  const lessonsValue = document.querySelector('[data-calc-lessons-value]');
  const breakdown = document.querySelector('[data-calc-breakdown]');
  const formula = document.querySelector('[data-calc-formula]');
  const bookingLink = document.querySelector('[data-calc-book]');
  const lessonsRange = form.querySelector('#calc-lessons');
  const priceNodes = form.querySelectorAll('[data-tariff-price]');
  let pulseTimer = null;

  const courseBySlug = new Map(COURSES.map((course) => [course.slug, course]));
  const tariffByCode = new Map(TARIFFS.map((tariff) => [tariff.code, tariff]));

  function selected(name) {
    return form.querySelector(`input[name="${name}"]:checked`)?.value;
  }

  function updateTariffPrices(courseSlug) {
    priceNodes.forEach((node) => {
      const tariffCode = node.dataset.tariffPrice;
      const price = PRICES[courseSlug]?.[tariffCode];
      if (price) node.textContent = formatRub(price);
    });
  }

  function render({ animate = false } = {}) {
    const course = selected('course');
    const tariff = selected('tariff');
    const duration = Number(selected('duration'));
    const lessons = Number(lessonsRange?.value ?? LESSONS_DEFAULT);

    if (!course || !tariff || !duration) return;

    const result = calculatePrice({ course, tariff, duration, lessons });
    const courseData = courseBySlug.get(course);
    const tariffData = tariffByCode.get(tariff);

    if (totalOutput) totalOutput.textContent = formatRub(result.total);
    if (perLessonOutput) perLessonOutput.textContent = formatRub(result.pricePerLesson);
    if (courseOutput) courseOutput.textContent = courseData.name;
    if (tariffOutput) tariffOutput.textContent = tariffData.name;
    if (durationOutput) durationOutput.textContent = `${duration} минут`;
    if (lessonsOutput) lessonsOutput.textContent = `${lessons} занятий`;
    if (breakdown) breakdown.textContent = `${formatRub(result.pricePerLesson)} × ${lessons} занятий`;
    if (formula) {
      formula.textContent =
        duration === 60
          ? `Цена за занятие 60 минут: ${formatRub(result.basePricePerLesson60)}.`
          : `Цена за 60 минут: ${formatRub(result.basePricePerLesson60)} × ${duration}/60. Итог округлён до рубля.`;
    }
    if (lessonsValue) lessonsValue.textContent = `${lessons} занятий`;
    if (lessonsRange) lessonsRange.setAttribute('aria-valuetext', `${lessons} занятий`);
    if (bookingLink) bookingLink.href = `booking.html?course=${encodeURIComponent(course)}`;
    updateTariffPrices(course);

    if (animate && summary) {
      summary.classList.remove('is-updating');
      // Перезапуск короткой анимации цены.
      void summary.offsetWidth;
      summary.classList.add('is-updating');
      window.clearTimeout(pulseTimer);
      pulseTimer = window.setTimeout(() => summary.classList.remove('is-updating'), 320);
    }
  }

  form.addEventListener('change', () => render({ animate: true }));
  form.addEventListener('input', (event) => {
    if (event.target.matches('#calc-lessons')) render({ animate: true });
  });
  form.addEventListener('submit', (event) => event.preventDefault());

  if (lessonsRange) {
    lessonsRange.min = String(LESSONS_MIN);
    lessonsRange.max = String(LESSONS_MAX);
    lessonsRange.value = String(LESSONS_DEFAULT);
  }

  // Переход из карточки курса: выбираем язык и показываем расчёт.
  document.querySelectorAll('[data-calc-course]').forEach((link) => {
    link.addEventListener('click', () => {
      const slug = link.dataset.calcCourse;
      const input = form.querySelector(`input[name="course"][value="${slug}"]`);
      if (input) {
        input.checked = true;
        render({ animate: true });
      }
    });
  });

  // Если пользователь открыл courses.html?course=italian#calculator, учитываем язык.
  const queryCourse = new URLSearchParams(window.location.search).get('course');
  if (queryCourse) {
    const input = form.querySelector(`input[name="course"][value="${queryCourse}"]`);
    if (input) input.checked = true;
  }

  render();
}
