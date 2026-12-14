import test from 'node:test';
import assert from 'node:assert/strict';

import {
  formatPhone,
  validateApplication,
  validateConsent,
  validateCourse,
  validateEmail,
  validateFullName,
  validatePhone,
} from '../site/js/validation.js';

test('ФИО: кириллица и пробелы, лишние пробелы нормализуются', () => {
  assert.deepEqual(validateFullName('  Иванова   Анна  Сергеевна '), {
    value: 'Иванова Анна Сергеевна',
    error: '',
  });
  assert.equal(validateFullName('Пётр Ёлкин').error, '');
});

test('ФИО: обязательное поле', () => {
  assert.equal(validateFullName('').error, 'Введите ФИО.');
  assert.equal(validateFullName('   ').error, 'Введите ФИО.');
});

test('ФИО: запрещены латиница, цифры, дефис и спецсимволы', () => {
  for (const value of ['Ivan Petrov', 'Иван 123', 'Иван-Пётр Сидоров', 'Анна@mail']) {
    assert.equal(validateFullName(value).error, 'ФИО может содержать только кириллицу и пробелы.');
  }
});

test('ФИО: минимум два слова и две буквы в слове', () => {
  assert.equal(validateFullName('Иванов').error, 'Укажите фамилию и имя — минимум два слова.');
  assert.equal(validateFullName('Иванов И').error, 'Каждое слово ФИО должно содержать минимум две буквы.');
  assert.equal(validateFullName('а'.repeat(61) + ' ' + 'б'.repeat(60)).error.includes('длиннее'), true);
});

test('Телефон: маска +7(XXX)-XXX-XX-XX', () => {
  assert.equal(formatPhone(''), '');
  assert.equal(formatPhone('9'), '+7(9');
  assert.equal(formatPhone('999'), '+7(999)');
  assert.equal(formatPhone('9991234567'), '+7(999)-123-45-67');
  assert.equal(formatPhone('8 999 123 45 67'), '+7(999)-123-45-67');
  assert.equal(formatPhone('+7 (999) 123-45-67'), '+7(999)-123-45-67');
  assert.equal(formatPhone('79991234567'), '+7(999)-123-45-67');
});

test('Телефон: валидация формата', () => {
  assert.equal(validatePhone('+7(495)-120-45-67').error, '');
  assert.equal(validatePhone('+7(999)-123-45-67').error, '');
  assert.equal(validatePhone('').error, 'Введите номер телефона.');
  for (const value of ['9991234567', '+7(999)-123-45-6', '+7(999) 123-45-67', '+8(999)-123-45-67', '+7(999)-123-45-678']) {
    assert.equal(validatePhone(value).error, 'Введите телефон в формате +7(XXX)-XXX-XX-XX.');
  }
});

test('Email: корректные форматы', () => {
  for (const value of ['anna@example.ru', 'A.Li+test@sub.example.com', 'user_name@mail-1.ru']) {
    assert.equal(validateEmail(value).error, '');
  }
  assert.equal(validateEmail('  ANNA@EXAMPLE.RU ').value, 'anna@example.ru');
});

test('Email: некорректные форматы и обязательность', () => {
  assert.equal(validateEmail('').error, 'Введите адрес электронной почты.');
  for (const value of ['anna', 'anna@', '@example.ru', 'anna@example', 'anna @example.ru', 'anna@.ru', 'anna@example..ru']) {
    assert.equal(validateEmail(value).error, 'Введите email в формате name@example.ru.');
  }
});

test('Курс и согласие', () => {
  assert.equal(validateCourse('english').error, '');
  assert.equal(validateCourse('').error, 'Выберите курс.');
  assert.equal(validateCourse('french').error, 'Выберите курс из списка.');
  assert.equal(validateConsent(true).error, '');
  assert.equal(validateConsent(false).error, 'Необходимо согласие на обработку персональных данных.');
  assert.equal(validateConsent('on').value, true);
});

test('Полная заявка: ошибки по всем полям и нормализованные данные', () => {
  const invalid = validateApplication({});
  assert.equal(invalid.valid, false);
  assert.deepEqual(Object.keys(invalid.errors).sort(), ['consent', 'course', 'email', 'fullName', 'phone']);

  const valid = validateApplication({
    fullName: '  Сидорова  Мария Петровна ',
    phone: '+7(495)-120-45-67',
    email: ' Maria@Example.RU ',
    course: 'italian',
    consent: true,
  });
  assert.equal(valid.valid, true);
  assert.deepEqual(valid.errors, {});
  assert.deepEqual(valid.data, {
    fullName: 'Сидорова Мария Петровна',
    phone: '+7(495)-120-45-67',
    email: 'maria@example.ru',
    course: 'italian',
    consent: true,
  });
});
