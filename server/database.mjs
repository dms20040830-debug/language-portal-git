import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PROJECT_ROOT = path.resolve(HERE, '..');
const DEFAULT_DB_PATH = path.join(PROJECT_ROOT, 'data', 'language-portal.sqlite');
const DEFAULT_SCHEMA_PATH = path.join(PROJECT_ROOT, 'database', 'schema.sql');
const DEFAULT_SEED_PATH = path.join(PROJECT_ROOT, 'database', 'seed.sql');

export function resolveDatabasePath(dbPath) {
  return dbPath ?? DEFAULT_DB_PATH;
}

/**
 * Открывает SQLite-базу, применяет схему и при пустом справочнике — seed.
 * Для тестов можно передать путь к временному файлу или ':memory:'.
 */
export function openDatabase({
  dbPath = DEFAULT_DB_PATH,
  schemaPath = DEFAULT_SCHEMA_PATH,
  seedPath = DEFAULT_SEED_PATH,
  reset = false,
} = {}) {
  const isMemory = dbPath === ':memory:';

  if (!isMemory) {
    const directory = path.dirname(path.resolve(dbPath));
    fs.mkdirSync(directory, { recursive: true });
    if (reset) {
      for (const suffix of ['', '-wal', '-shm']) {
        fs.rmSync(`${dbPath}${suffix}`, { force: true });
      }
    }
  }

  const db = new DatabaseSync(dbPath);
  db.exec('PRAGMA foreign_keys = ON;');
  db.exec('PRAGMA busy_timeout = 5000;');
  if (!isMemory) {
    db.exec('PRAGMA journal_mode = WAL;');
  }

  db.exec(fs.readFileSync(schemaPath, 'utf8'));

  const { count } = db.prepare('SELECT COUNT(*) AS count FROM courses').get();
  if (Number(count) === 0) {
    db.exec(fs.readFileSync(seedPath, 'utf8'));
  }

  return db;
}

export function getCatalog(db) {
  const courses = db
    .prepare(
      `SELECT id, slug, name, description, image, price_from AS priceFrom, sort_order AS sortOrder
       FROM courses ORDER BY sort_order, id`,
    )
    .all();
  const tariffs = db
    .prepare('SELECT id, code, name, description, sort_order AS sortOrder FROM tariffs ORDER BY sort_order, id')
    .all();
  const priceRows = db
    .prepare(
      `SELECT tp.course_id AS courseId, t.code AS tariffCode, tp.price_per_lesson AS pricePerLesson
       FROM tariff_prices tp
       JOIN tariffs t ON t.id = tp.tariff_id`,
    )
    .all();

  return {
    courses: courses.map((course) => ({
      ...course,
      prices: Object.fromEntries(
        priceRows
          .filter((row) => row.courseId === course.id)
          .map((row) => [row.tariffCode, row.pricePerLesson]),
      ),
    })),
    tariffs,
  };
}

/**
 * Сохраняет прошедшую валидацию заявку и возвращает её номер и время создания.
 */
export function createApplication(db, data) {
  const course = db.prepare('SELECT id, slug FROM courses WHERE slug = ?').get(data.course);
  if (!course) {
    throw new Error('COURSE_NOT_FOUND');
  }

  const createdAt = new Date().toISOString();
  let applicationId;

  db.exec('BEGIN IMMEDIATE;');
  try {
    const result = db
      .prepare(
        `INSERT INTO applications (full_name, phone, email, course_id, consent, status, source, created_at)
         VALUES (?, ?, ?, ?, 1, 'new', 'website', ?)`,
      )
      .run(data.fullName, data.phone, data.email, course.id, createdAt);

    applicationId = Number(result.lastInsertRowid);
    const year = createdAt.slice(0, 4);
    const publicId = `LP-${year}-${String(applicationId).padStart(6, '0')}`;

    db.prepare('UPDATE applications SET public_id = ? WHERE id = ?').run(publicId, applicationId);
    db.exec('COMMIT;');

    return { id: applicationId, publicId, createdAt };
  } catch (error) {
    db.exec('ROLLBACK;');
    throw error;
  }
}
