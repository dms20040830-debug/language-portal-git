import test from 'node:test';
import assert from 'node:assert/strict';

import { COURSES, DURATIONS, LESSONS_MAX, LESSONS_MIN, PRICES, TARIFFS } from '../site/js/catalog.js';
import { calculatePrice, formatRub } from '../site/js/pricing.js';

test('Каталог содержит четыре курса и три тарифа', () => {
  assert.deepEqual(COURSES.map((course) => course.slug), ['english', 'chinese', 'italian', 'spanish']);
  assert.deepEqual(TARIFFS.map((tariff) => tariff.code), ['economy', 'comfort', 'intensive']);
  assert.deepEqual(DURATIONS, [45, 60, 90]);
  assert.equal(LESSONS_MIN, 8);
  assert.equal(LESSONS_MAX, 15);
});

test('Тарифная сетка совпадает с данными задания', () => {
  assert.deepEqual(PRICES, {
    english: { economy: 500, comfort: 550, intensive: 650 },
    chinese: { economy: 700, comfort: 760, intensive: 820 },
    italian: { economy: 650, comfort: 720, intensive: 800 },
    spanish: { economy: 600, comfort: 700, intensive: 780 },
  });
});

test('Пример из задания: китайский, комфортный, 10 занятий по 60 минут = 7600 ₽', () => {
  const result = calculatePrice({ course: 'chinese', tariff: 'comfort', duration: 60, lessons: 10 });
  assert.equal(result.total, 7600);
  assert.equal(result.pricePerLesson, 760);
  assert.equal(result.basePricePerLesson60, 760);
});

test('Для 60 минут итог равен цене тарифа × количеству занятий', () => {
  for (const course of COURSES) {
    for (const tariff of TARIFFS) {
      for (let lessons = LESSONS_MIN; lessons <= LESSONS_MAX; lessons += 1) {
        const result = calculatePrice({ course: course.slug, tariff: tariff.code, duration: 60, lessons });
        assert.equal(result.total, PRICES[course.slug][tariff.code] * lessons);
      }
    }
  }
});

test('Длительность 45 и 90 минут пересчитывается пропорционально с округлением до рубля', () => {
  const short = calculatePrice({ course: 'english', tariff: 'comfort', duration: 45, lessons: 10 });
  assert.equal(short.pricePerLesson, 413);
  assert.equal(short.total, 4130);

  const long = calculatePrice({ course: 'chinese', tariff: 'intensive', duration: 90, lessons: 8 });
  assert.equal(long.pricePerLesson, 1230);
  assert.equal(long.total, 9840);
});

test('Некорректные параметры расчёта отклоняются', () => {
  assert.throws(() => calculatePrice({ course: 'french', tariff: 'economy', duration: 60, lessons: 10 }), /Неизвестный курс/);
  assert.throws(() => calculatePrice({ course: 'english', tariff: 'vip', duration: 60, lessons: 10 }), /Неизвестный курс/);
  assert.throws(() => calculatePrice({ course: 'english', tariff: 'economy', duration: 30, lessons: 10 }), /длительность/);
  assert.throws(() => calculatePrice({ course: 'english', tariff: 'economy', duration: 60, lessons: 7 }), /от 8 до 15/);
  assert.throws(() => calculatePrice({ course: 'english', tariff: 'economy', duration: 60, lessons: 16 }), /от 8 до 15/);
  assert.throws(() => calculatePrice({ course: 'english', tariff: 'economy', duration: 60, lessons: 10.5 }), /от 8 до 15/);
});

test('Форматирование рублей в русской локали', () => {
  assert.equal(formatRub(7600).replace(/\u00a0/g, ' '), '7 600 ₽');
});
