import {
  BASE_DURATION,
  DURATIONS,
  LESSONS_MAX,
  LESSONS_MIN,
  PRICES,
} from './catalog.js';

const rubFormatter = new Intl.NumberFormat('ru-RU');

export function formatRub(value) {
  return `${rubFormatter.format(value)} ₽`;
}

/**
 * Ориентировочная стоимость курса за месяц.
 * В исходных данных цены даны за занятие 60 минут. Для другой длительности
 * применяется пропорциональный пересчёт, итог округляется до рубля.
 */
export function calculatePrice({ course, tariff, duration, lessons }) {
  const basePrice = PRICES[course]?.[tariff];
  if (!basePrice) {
    throw new RangeError('Неизвестный курс или тариф.');
  }
  if (!DURATIONS.includes(duration)) {
    throw new RangeError('Недопустимая длительность занятия.');
  }
  if (!Number.isInteger(lessons) || lessons < LESSONS_MIN || lessons > LESSONS_MAX) {
    throw new RangeError(`Количество занятий должно быть от ${LESSONS_MIN} до ${LESSONS_MAX}.`);
  }

  const pricePerLesson = Math.round((basePrice * duration) / BASE_DURATION);
  return {
    course,
    tariff,
    duration,
    lessons,
    basePricePerLesson60: basePrice,
    pricePerLesson,
    total: pricePerLesson * lessons,
  };
}
