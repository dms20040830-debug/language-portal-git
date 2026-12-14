/**
 * Учебный каталог «Языкового портала».
 * Данные синхронизированы с database/seed.sql и файлами kursy.txt и
 * dannye_dlya_rascheta_stoimosti_kursa.txt из задания.
 */

export const COURSES = [
  {
    slug: 'english',
    name: 'Английский язык',
    nativeName: 'English',
    shortName: 'Английский',
    badge: 'Самый популярный',
    description:
      'Интенсивный онлайн-курс, который подходит взрослым людям любого возраста, желающим говорить бегло на самом популярном языке мира.',
    image: 'assets/img/english-illustration.jpg',
    accent: 'sun',
  },
  {
    slug: 'chinese',
    name: 'Китайский язык',
    nativeName: '中文',
    shortName: 'Китайский',
    badge: 'Язык будущего',
    description:
      'Интенсивный онлайн-курс, который подходит людям любого возраста, желающим свободно общаться на одном из самых перспективных языков мира.',
    image: 'assets/img/chinese-chalkboard.jpg',
    accent: 'coral',
  },
  {
    slug: 'italian',
    name: 'Итальянский язык',
    nativeName: 'Italiano',
    shortName: 'Итальянский',
    badge: 'Для путешествий',
    description:
      'Курс для людей, отправляющихся в путешествие по Италии, Швейцарии, Сан-Марино или Ватикану. Владея итальянским языком, Вы всегда сможете сориентироваться в сложных ситуациях во время туристической поездки и будете чувствовать себя уверенно.',
    image: 'assets/img/italian-woman.jpg',
    accent: 'sage',
  },
  {
    slug: 'spanish',
    name: 'Испанский язык',
    nativeName: 'Español',
    shortName: 'Испанский',
    badge: 'Свободно и без акцента',
    description:
      'Интенсивный курс онлайн-обучения для тех, кто желает разговаривать на иностранном языке свободно и без акцента.',
    image: 'assets/img/spanish-illustration.jpg',
    accent: 'peach',
  },
];

export const TARIFFS = [
  {
    code: 'economy',
    name: 'Выгодный',
    description: 'Дешевле, но без отмен и переносов.',
  },
  {
    code: 'comfort',
    name: 'Комфортный',
    description: 'Дороже, но можно отменять уроки.',
  },
  {
    code: 'intensive',
    name: 'Усиленный',
    description: 'Избранные преподаватели и сопровождение методиста.',
  },
];

/** Цены за одно занятие продолжительностью 60 минут, рублей. */
export const PRICES = {
  english: { economy: 500, comfort: 550, intensive: 650 },
  chinese: { economy: 700, comfort: 760, intensive: 820 },
  italian: { economy: 650, comfort: 720, intensive: 800 },
  spanish: { economy: 600, comfort: 700, intensive: 780 },
};

export const DURATIONS = [45, 60, 90];
export const BASE_DURATION = 60;
export const LESSONS_MIN = 8;
export const LESSONS_MAX = 15;
export const LESSONS_DEFAULT = 10;

export const REVIEWS = [
  {
    author: 'Мария К.',
    initials: 'МК',
    course: 'Испанский язык',
    rating: 5,
    text: 'Занималась испанским с нуля. Через три месяца уже заказала кофе и поговорила с продавцом в Мадриде — без паники и переводчика.',
    tone: 'coral',
  },
  {
    author: 'Алексей Р.',
    initials: 'АР',
    course: 'Китайский язык',
    rating: 5,
    text: 'Китайский всегда казался чем-то невозможным. В группе из шести человек успеваю спросить всё, что нужно, а преподаватель объясняет тоны так, что наконец-то получается.',
    tone: 'sage',
  },
  {
    author: 'Дмитрий С.',
    initials: 'ДС',
    course: 'Итальянский язык',
    rating: 5,
    text: 'Итальянский брал для поездки. Понравилось, что можно перенести урок, если сорвался рабочий день: комфортный тариф реально работает.',
    tone: 'sun',
  },
  {
    author: 'Ольга В.',
    initials: 'ОВ',
    course: 'Английский язык',
    rating: 5,
    text: 'Наконец-то перестала бояться говорить. Атмосфера на уроках живая, а домашние задания короткие и по делу.',
    tone: 'peach',
  },
];

export function getCourse(slug) {
  return COURSES.find((course) => course.slug === slug);
}

export function getTariff(code) {
  return TARIFFS.find((tariff) => tariff.code === code);
}
