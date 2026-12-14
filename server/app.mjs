import fs from 'node:fs';
import fsp from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { createApplication, getCatalog, openDatabase } from './database.mjs';
import { validateApplication } from '../site/js/validation.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DEFAULT_SITE_ROOT = path.resolve(HERE, '..', 'site');
const MAX_BODY_BYTES = 20 * 1024;

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml; charset=utf-8',
  '.ico': 'image/x-icon',
  '.txt': 'text/plain; charset=utf-8',
  '.woff2': 'font/woff2',
};

const SECURITY_HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Content-Security-Policy':
    "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; " +
    "script-src 'self'; connect-src 'self'; font-src 'self'; base-uri 'self'; " +
    "form-action 'self'; frame-ancestors 'none'",
};

function sendJson(res, statusCode, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(statusCode, {
    ...SECURITY_HEADERS,
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(body),
    'Cache-Control': 'no-store',
  });
  res.end(body);
}

function readJsonBody(req) {
  return new Promise((resolve, reject) => {
    const contentType = String(req.headers['content-type'] ?? '').toLowerCase();
    if (!contentType.startsWith('application/json')) {
      reject(Object.assign(new Error('UNSUPPORTED_MEDIA_TYPE'), { statusCode: 415 }));
      return;
    }

    let size = 0;
    let tooLarge = false;
    const chunks = [];

    req.on('data', (chunk) => {
      size += chunk.length;
      if (size > MAX_BODY_BYTES) {
        tooLarge = true;
        return;
      }
      chunks.push(chunk);
    });

    req.on('end', () => {
      if (tooLarge) {
        reject(Object.assign(new Error('PAYLOAD_TOO_LARGE'), { statusCode: 413 }));
        return;
      }
      const text = Buffer.concat(chunks).toString('utf8').trim();
      if (!text) {
        reject(Object.assign(new Error('EMPTY_BODY'), { statusCode: 400 }));
        return;
      }
      try {
        resolve(JSON.parse(text));
      } catch {
        reject(Object.assign(new Error('INVALID_JSON'), { statusCode: 400 }));
      }
    });

    req.on('error', reject);
  });
}

function isInside(parent, candidate) {
  const relative = path.relative(parent, candidate);
  return relative !== '' && !relative.startsWith('..') && !path.isAbsolute(relative);
}

async function resolveStaticFile(siteRoot, pathname) {
  let decoded;
  try {
    decoded = decodeURIComponent(pathname);
  } catch {
    return null;
  }

  if (decoded.includes('\0')) {
    return null;
  }

  let relative = decoded.replace(/^\/+/, '');
  if (!relative || decoded.endsWith('/')) {
    relative = path.join(relative, 'index.html');
  }

  let candidate = path.resolve(siteRoot, relative);
  if (!isInside(siteRoot, candidate)) {
    return null;
  }

  try {
    const stat = await fsp.stat(candidate);
    if (stat.isDirectory()) {
      candidate = path.join(candidate, 'index.html');
      const indexStat = await fsp.stat(candidate);
      return indexStat.isFile() && isInside(siteRoot, candidate) ? candidate : null;
    }
    return stat.isFile() ? candidate : null;
  } catch {
    return null;
  }
}

async function sendFile(res, filePath, method) {
  const extension = path.extname(filePath).toLowerCase();
  const headers = {
    ...SECURITY_HEADERS,
    'Content-Type': MIME_TYPES[extension] ?? 'application/octet-stream',
    'Cache-Control': extension === '.html' ? 'no-cache' : 'public, max-age=3600',
  };

  const stat = await fsp.stat(filePath);
  headers['Content-Length'] = stat.size;
  res.writeHead(200, headers);
  if (method === 'HEAD') {
    res.end();
    return;
  }

  await new Promise((resolve, reject) => {
    const stream = fs.createReadStream(filePath);
    stream.on('error', reject);
    stream.on('end', resolve);
    stream.pipe(res);
  });
}

async function sendNotFound(res, siteRoot, method) {
  const page = path.join(siteRoot, '404.html');
  try {
    const stat = await fsp.stat(page);
    if (stat.isFile()) {
      const html = await fsp.readFile(page);
      res.writeHead(404, {
        ...SECURITY_HEADERS,
        'Content-Type': 'text/html; charset=utf-8',
        'Content-Length': html.length,
        'Cache-Control': 'no-cache',
      });
      res.end(method === 'HEAD' ? undefined : html);
      return;
    }
  } catch {
    // Ниже отдаём простой текстовый ответ.
  }

  res.writeHead(404, {
    ...SECURITY_HEADERS,
    'Content-Type': 'text/plain; charset=utf-8',
    'Cache-Control': 'no-cache',
  });
  res.end(method === 'HEAD' ? undefined : 'Страница не найдена');
}

/**
 * Создаёт HTTP-сервер приложения. Возвращает server, db и функцию close().
 */
export function createApp({
  dbPath,
  schemaPath,
  seedPath,
  resetDatabase = false,
  siteRoot = DEFAULT_SITE_ROOT,
  db,
} = {}) {
  const database = db ?? openDatabase({ dbPath, schemaPath, seedPath, reset: resetDatabase });
  const siteRootResolved = path.resolve(siteRoot);

  const server = http.createServer((req, res) => {
    handleRequest(req, res, { database, siteRoot: siteRootResolved }).catch((error) => {
      console.error('[language-portal]', error);
      if (!res.headersSent) {
        sendJson(res, 500, { ok: false, message: 'Внутренняя ошибка сервера. Попробуйте позже.' });
      } else {
        res.destroy();
      }
    });
  });

  async function close() {
    await new Promise((resolve) => {
      server.close(resolve);
      // Не ждём keep-alive соединения браузера/тестового клиента.
      server.closeAllConnections?.();
    });
    database.close();
  }

  return { server, db: database, close };
}

async function handleRequest(req, res, { database, siteRoot }) {
  const method = req.method ?? 'GET';
  const requestUrl = new URL(req.url ?? '/', 'http://localhost');
  const { pathname } = requestUrl;

  if (pathname.startsWith('/api/')) {
    if (pathname === '/api/health') {
      if (method !== 'GET') {
        res.setHeader('Allow', 'GET');
        sendJson(res, 405, { ok: false, message: 'Метод не поддерживается.' });
        return;
      }
      sendJson(res, 200, { ok: true, service: 'language-portal', time: new Date().toISOString() });
      return;
    }

    if (pathname === '/api/catalog') {
      if (method !== 'GET') {
        res.setHeader('Allow', 'GET');
        sendJson(res, 405, { ok: false, message: 'Метод не поддерживается.' });
        return;
      }
      sendJson(res, 200, { ok: true, ...getCatalog(database) });
      return;
    }

    if (pathname === '/api/applications') {
      if (method !== 'POST') {
        res.setHeader('Allow', 'POST');
        sendJson(res, 405, { ok: false, message: 'Метод не поддерживается.' });
        return;
      }

      let payload;
      try {
        payload = await readJsonBody(req);
      } catch (error) {
        const statusCode = error.statusCode ?? 400;
        sendJson(res, statusCode, {
          ok: false,
          message:
            statusCode === 415
              ? 'Ожидается JSON.'
              : statusCode === 413
                ? 'Слишком большой запрос.'
                : 'Некорректный JSON.',
        });
        return;
      }

      const validation = validateApplication(payload);
      if (!validation.valid) {
        sendJson(res, 422, {
          ok: false,
          message: 'Проверьте поля формы.',
          errors: validation.errors,
        });
        return;
      }

      try {
        const application = createApplication(database, validation.data);
        sendJson(res, 201, {
          ok: true,
          message: 'Заявка принята.',
          application: { publicId: application.publicId, createdAt: application.createdAt },
        });
      } catch (error) {
        if (error.message === 'COURSE_NOT_FOUND') {
          sendJson(res, 422, {
            ok: false,
            message: 'Проверьте поля формы.',
            errors: { course: 'Выберите курс из списка.' },
          });
          return;
        }
        throw error;
      }
      return;
    }

    sendJson(res, 404, { ok: false, message: 'Метод API не найден.' });
    return;
  }

  if (method !== 'GET' && method !== 'HEAD') {
    res.setHeader('Allow', 'GET, HEAD');
    sendJson(res, 405, { ok: false, message: 'Метод не поддерживается.' });
    return;
  }

  const filePath = await resolveStaticFile(siteRoot, pathname);
  if (!filePath) {
    await sendNotFound(res, siteRoot, method);
    return;
  }

  await sendFile(res, filePath, method);
}
