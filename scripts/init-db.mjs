import { openDatabase } from '../server/database.mjs';

const reset = process.argv.includes('--reset');
const db = openDatabase({ reset });

const counts = {
  courses: db.prepare('SELECT COUNT(*) AS count FROM courses').get().count,
  tariffs: db.prepare('SELECT COUNT(*) AS count FROM tariffs').get().count,
  prices: db.prepare('SELECT COUNT(*) AS count FROM tariff_prices').get().count,
  groups: db.prepare('SELECT COUNT(*) AS count FROM study_groups').get().count,
  reviews: db.prepare('SELECT COUNT(*) AS count FROM reviews').get().count,
  applications: db.prepare('SELECT COUNT(*) AS count FROM applications').get().count,
};

console.log(reset ? 'База данных пересоздана.' : 'База данных инициализирована.');
console.table(counts);
db.close();
