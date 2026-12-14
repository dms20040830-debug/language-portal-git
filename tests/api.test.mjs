import test, { after, before } from 'node:test';
import assert from 'node:assert/strict';

import { createApp } from '../server/app.mjs';

let app;
let baseUrl;

before(async () => {
  app = createApp({ dbPath: ':memory:' });
  await new Promise((resolve, reject) => {
    app.server.once('error', reject);
    app.server.listen(0, '127.0.0.1', resolve);
  });
  const address = app.server.address();
  baseUrl = `http://127.0.0.1:${address.port}`;
});

after(async () => {
  await app.close();
});

function validPayload(overrides = {}) {
  return {
    fullName: 'Иванова Анна Сергеевна',
    phone: '+7(999)-123-45-67',
    email: 'anna@example.ru',
    course: 'english',
    consent: true,
    ...overrides,
  };
}

async function submit(payload, headers = { 'Content-Type': 'application/json' }) {
  return fetch(`${baseUrl}/api/applications`, {
    method: 'POST',
    headers,
    body: JSON.stringify(payload),
  });
}

test('GET /api/health отвечает 200', async () => {
  const response = await fetch(`${baseUrl}/api/health`);
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('x-content-type-options'), 'nosniff');
  const body = await response.json();
  assert.equal(body.ok, true);
  assert.equal(body.service, 'language-portal');
});

test('GET /api/catalog возвращает курсы и цены из БД', async () => {
  const response = await fetch(`${baseUrl}/api/catalog`);
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.courses.length, 4);
  assert.equal(body.courses.find((course) => course.slug === 'chinese').prices.comfort, 760);
});

test('Статические страницы и 404 отдаются с корректными заголовками', async () => {
  const home = await fetch(`${baseUrl}/`);
  assert.equal(home.status, 200);
  assert.match(home.headers.get('content-type'), /^text\/html/);
  assert.match(home.headers.get('content-security-policy'), /script-src 'self'/);
  assert.match(await home.text(), /Записаться на бесплатный урок/);

  const missing = await fetch(`${baseUrl}/no-such-page`);
  assert.equal(missing.status, 404);
  assert.match(await missing.text(), /Такой страницы пока нет/);
});

test('POST /api/applications сохраняет валидную заявку', async () => {
  const beforeCount = app.db.prepare('SELECT COUNT(*) AS count FROM applications').get().count;
  const response = await submit(validPayload());
  assert.equal(response.status, 201);
  const body = await response.json();
  assert.equal(body.ok, true);
  assert.match(body.application.publicId, /^LP-\d{4}-\d{6}$/);
  assert.ok(!Number.isNaN(Date.parse(body.application.createdAt)));

  const afterCount = app.db.prepare('SELECT COUNT(*) AS count FROM applications').get().count;
  assert.equal(afterCount, beforeCount + 1);

  const row = app.db
    .prepare(
      `SELECT a.public_id, a.full_name, a.phone, a.email, a.consent, c.slug
       FROM applications a JOIN courses c ON c.id = a.course_id
       WHERE a.public_id = ?`,
    )
    .get(body.application.publicId);
  assert.equal(row.slug, 'english');
  assert.equal(row.full_name, 'Иванова Анна Сергеевна');
  assert.equal(row.consent, 1);
});

test('POST /api/applications возвращает 422 и ошибки по полям, не сохраняя заявку', async () => {
  const beforeCount = app.db.prepare('SELECT COUNT(*) AS count FROM applications').get().count;
  const response = await submit(
    validPayload({
      fullName: 'Ivan Petrov',
      phone: '123',
      email: 'not-an-email',
      course: 'french',
      consent: false,
    }),
  );
  assert.equal(response.status, 422);
  const body = await response.json();
  assert.equal(body.ok, false);
  assert.deepEqual(Object.keys(body.errors).sort(), ['consent', 'course', 'email', 'fullName', 'phone']);
  assert.equal(body.errors.fullName, 'ФИО может содержать только кириллицу и пробелы.');

  const afterCount = app.db.prepare('SELECT COUNT(*) AS count FROM applications').get().count;
  assert.equal(afterCount, beforeCount);
});

test('POST /api/applications проверяет формат и размер тела', async () => {
  const wrongType = await fetch(`${baseUrl}/api/applications`, {
    method: 'POST',
    headers: { 'Content-Type': 'text/plain' },
    body: 'hello',
  });
  assert.equal(wrongType.status, 415);

  const malformed = await fetch(`${baseUrl}/api/applications`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: '{"fullName":',
  });
  assert.equal(malformed.status, 400);

  const huge = await fetch(`${baseUrl}/api/applications`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ padding: 'x'.repeat(25000) }),
  });
  assert.equal(huge.status, 413);

  const empty = await fetch(`${baseUrl}/api/applications`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: '',
  });
  assert.equal(empty.status, 400);
});

test('Неподдерживаемые методы API возвращают 405', async () => {
  const response = await fetch(`${baseUrl}/api/applications`);
  assert.equal(response.status, 405);
  assert.equal(response.headers.get('allow'), 'POST');
});

test('Курс проверяется по базе, даже если клиент прислал неизвестный slug', async () => {
  const response = await submit(validPayload({ course: 'french' }));
  assert.equal(response.status, 422);
  const body = await response.json();
  assert.equal(body.errors.course, 'Выберите курс из списка.');
});
