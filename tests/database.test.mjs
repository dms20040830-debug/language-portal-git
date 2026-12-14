import test from 'node:test';
import assert from 'node:assert/strict';

import { createApplication, getCatalog, openDatabase } from '../server/database.mjs';

function withDatabase(callback) {
  const db = openDatabase({ dbPath: ':memory:' });
  try {
    return callback(db);
  } finally {
    db.close();
  }
}

test('Схема и seed создают справочники курсов, тарифов и цен', () => {
  withDatabase((db) => {
    assert.equal(db.prepare('SELECT COUNT(*) AS count FROM courses').get().count, 4);
    assert.equal(db.prepare('SELECT COUNT(*) AS count FROM tariffs').get().count, 3);
    assert.equal(db.prepare('SELECT COUNT(*) AS count FROM tariff_prices').get().count, 12);
    assert.equal(db.prepare('SELECT COUNT(*) AS count FROM study_groups').get().count, 4);
    assert.equal(db.prepare('SELECT COUNT(*) AS count FROM reviews').get().count, 4);
    assert.equal(db.prepare('SELECT COUNT(*) AS count FROM applications').get().count, 0);

    const catalog = getCatalog(db);
    assert.deepEqual(catalog.courses[0].prices, { economy: 500, comfort: 550, intensive: 650 });
    assert.deepEqual(catalog.courses[1].prices, { economy: 700, comfort: 760, intensive: 820 });
    assert.equal(catalog.courses[2].name, 'Итальянский язык');
    assert.equal(catalog.courses[3].slug, 'spanish');
  });
});

test('Заявка сохраняется в БД с публичным номером', () => {
  withDatabase((db) => {
    const first = createApplication(db, {
      fullName: 'Иванова Анна Сергеевна',
      phone: '+7(999)-123-45-67',
      email: 'anna@example.ru',
      course: 'english',
      consent: true,
    });
    const second = createApplication(db, {
      fullName: 'Петров Пётр Петрович',
      phone: '+7(495)-120-45-67',
      email: 'petr@example.ru',
      course: 'chinese',
      consent: true,
    });

    assert.match(first.publicId, /^LP-\d{4}-\d{6}$/);
    assert.match(second.publicId, /^LP-\d{4}-\d{6}$/);
    assert.notEqual(first.publicId, second.publicId);
    assert.ok(first.id > 0);
    assert.ok(!Number.isNaN(Date.parse(first.createdAt)));

    const row = db
      .prepare(
        `SELECT public_id, full_name, phone, email, course_id, consent, status, source
         FROM applications WHERE id = ?`,
      )
      .get(first.id);
    assert.equal(row.public_id, first.publicId);
    assert.equal(row.full_name, 'Иванова Анна Сергеевна');
    assert.equal(row.phone, '+7(999)-123-45-67');
    assert.equal(row.email, 'anna@example.ru');
    assert.equal(row.course_id, 1);
    assert.equal(row.consent, 1);
    assert.equal(row.status, 'new');
    assert.equal(row.source, 'website');
  });
});

test('Заявка на несуществующий курс не сохраняется', () => {
  withDatabase((db) => {
    assert.throws(
      () =>
        createApplication(db, {
          fullName: 'Иванова Анна Сергеевна',
          phone: '+7(999)-123-45-67',
          email: 'anna@example.ru',
          course: 'french',
          consent: true,
        }),
      /COURSE_NOT_FOUND/,
    );
    assert.equal(db.prepare('SELECT COUNT(*) AS count FROM applications').get().count, 0);
  });
});

test('Ограничения БД: формат телефона, согласие и размер группы', () => {
  withDatabase((db) => {
    const insertGroup = db.prepare(
      `INSERT INTO study_groups
        (id, name, course_id, tariff_id, format, capacity, schedule_text, starts_on)
       VALUES (?, ?, 1, 1, ?, ?, 'Пн · 10:00', '2027-02-01')`,
    );

    assert.throws(() => insertGroup.run(100, 'Слишком маленькая группа', 'group', 5), /CHECK constraint failed/);
    assert.throws(() => insertGroup.run(101, 'Слишком большая группа', 'group', 9), /CHECK constraint failed/);
    assert.throws(() => insertGroup.run(102, 'Индивидуально на двоих', 'individual', 2), /CHECK constraint failed/);
    assert.doesNotThrow(() => insertGroup.run(103, 'Группа 6 человек', 'group', 6));

    const insertApplication = db.prepare(
      `INSERT INTO applications (full_name, phone, email, course_id, consent)
       VALUES ('Иванов Иван', ?, 'ivan@example.ru', 1, 1)`,
    );
    assert.throws(() => insertApplication.run('+7(999) 123-45-67'), /CHECK constraint failed/);
    assert.throws(() => insertApplication.run('8(999)-123-45-67'), /CHECK constraint failed/);
    assert.doesNotThrow(() => insertApplication.run('+7(999)-123-45-67'));

    const insertWithoutConsent = db.prepare(
      `INSERT INTO applications (full_name, phone, email, course_id, consent)
       VALUES ('Иванов Иван', '+7(999)-123-45-67', 'ivan@example.ru', 1, 0)`,
    );
    assert.throws(() => insertWithoutConsent.run(), /CHECK constraint failed/);
  });
});
