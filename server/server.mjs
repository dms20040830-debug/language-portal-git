import { createApp } from './app.mjs';

const port = Number.parseInt(process.env.PORT ?? '3000', 10);
const host = process.env.HOST ?? '127.0.0.1';

if (!Number.isInteger(port) || port < 1 || port > 65535) {
  console.error('Некорректный PORT. Укажите число от 1 до 65535.');
  process.exit(1);
}

const { server, db, close } = createApp();

server.listen(port, host, () => {
  console.log(`Языковой портал запущен: http://${host}:${port}`);
  console.log(`SQLite: ${db.location ? db.location() : 'data/language-portal.sqlite'}`);
});

let shuttingDown = false;
async function shutdown(signal) {
  if (shuttingDown) return;
  shuttingDown = true;
  console.log(`\n${signal}: завершение работы сервера…`);
  await close();
  process.exit(0);
}

process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));
