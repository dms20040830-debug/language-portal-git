-- База данных школы иностранных языков «Языковой портал».
-- СУБД: SQLite 3 (встроенный модуль node:sqlite, Node.js 22.13+ / 24).
-- Схема покрывает заявки на бесплатный урок, оплату, зачисление,
-- учебные группы, сертификаты и рассылку уведомлений.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS courses (
    id          INTEGER PRIMARY KEY,
    slug        TEXT    NOT NULL UNIQUE,
    name        TEXT    NOT NULL UNIQUE,
    description TEXT    NOT NULL,
    image       TEXT    NOT NULL,
    price_from  INTEGER NOT NULL CHECK (price_from > 0),
    sort_order  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tariffs (
    id          INTEGER PRIMARY KEY,
    code        TEXT    NOT NULL UNIQUE CHECK (code IN ('economy', 'comfort', 'intensive')),
    name        TEXT    NOT NULL UNIQUE,
    description TEXT    NOT NULL,
    sort_order  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tariff_prices (
    course_id       INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    tariff_id       INTEGER NOT NULL REFERENCES tariffs(id) ON DELETE CASCADE,
    price_per_lesson INTEGER NOT NULL CHECK (price_per_lesson > 0),
    PRIMARY KEY (course_id, tariff_id)
);

CREATE TABLE IF NOT EXISTS managers (
    id        INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email     TEXT NOT NULL UNIQUE,
    phone     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS teachers (
    id               INTEGER PRIMARY KEY,
    full_name        TEXT NOT NULL,
    languages        TEXT NOT NULL,
    bio              TEXT NOT NULL DEFAULT '',
    experience_years INTEGER NOT NULL CHECK (experience_years >= 0),
    is_native_speaker INTEGER NOT NULL DEFAULT 0 CHECK (is_native_speaker IN (0, 1))
);

CREATE TABLE IF NOT EXISTS study_groups (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE,
    course_id     INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
    tariff_id     INTEGER NOT NULL REFERENCES tariffs(id) ON DELETE RESTRICT,
    teacher_id    INTEGER REFERENCES teachers(id) ON DELETE SET NULL,
    manager_id    INTEGER REFERENCES managers(id) ON DELETE SET NULL,
    format        TEXT NOT NULL DEFAULT 'group' CHECK (format IN ('group', 'individual')),
    capacity      INTEGER NOT NULL,
    schedule_text TEXT NOT NULL,
    starts_on     TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'planned'
                  CHECK (status IN ('planned', 'active', 'completed', 'cancelled')),
    created_at    TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    CHECK (
        (format = 'group' AND capacity BETWEEN 6 AND 8)
        OR (format = 'individual' AND capacity = 1)
    )
);

CREATE TABLE IF NOT EXISTS clients (
    id         INTEGER PRIMARY KEY,
    full_name  TEXT NOT NULL CHECK (length(trim(full_name)) >= 2),
    phone      TEXT NOT NULL,
    email      TEXT NOT NULL,
    consent    INTEGER NOT NULL DEFAULT 1 CHECK (consent IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS applications (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    public_id   TEXT UNIQUE,
    client_id   INTEGER REFERENCES clients(id) ON DELETE SET NULL,
    full_name   TEXT NOT NULL CHECK (length(trim(full_name)) BETWEEN 2 AND 120),
    phone       TEXT NOT NULL CHECK (
                    phone GLOB '+7([0-9][0-9][0-9])-[0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                ),
    email       TEXT NOT NULL CHECK (email LIKE '%_@_%._%'),
    course_id   INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
    consent     INTEGER NOT NULL CHECK (consent = 1),
    status      TEXT NOT NULL DEFAULT 'new'
                CHECK (status IN ('new', 'contacted', 'enrolled', 'rejected')),
    source      TEXT NOT NULL DEFAULT 'website',
    comment     TEXT,
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    processed_at TEXT,
    manager_id  INTEGER REFERENCES managers(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS students (
    id          INTEGER PRIMARY KEY,
    client_id   INTEGER NOT NULL UNIQUE REFERENCES clients(id) ON DELETE RESTRICT,
    status      TEXT NOT NULL DEFAULT 'active'
                CHECK (status IN ('active', 'paused', 'graduated', 'archived')),
    enrolled_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS payments (
    id              INTEGER PRIMARY KEY,
    client_id       INTEGER NOT NULL REFERENCES clients(id) ON DELETE RESTRICT,
    application_id  INTEGER REFERENCES applications(id) ON DELETE SET NULL,
    course_id       INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
    tariff_id       INTEGER NOT NULL REFERENCES tariffs(id) ON DELETE RESTRICT,
    amount          INTEGER NOT NULL CHECK (amount > 0),
    document_number TEXT NOT NULL,
    paid_at         TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'confirmed', 'rejected')),
    manager_id      INTEGER REFERENCES managers(id) ON DELETE SET NULL,
    created_at      TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS enrollments (
    id          INTEGER PRIMARY KEY,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    course_id   INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
    tariff_id   INTEGER NOT NULL REFERENCES tariffs(id) ON DELETE RESTRICT,
    group_id    INTEGER REFERENCES study_groups(id) ON DELETE SET NULL,
    status      TEXT NOT NULL DEFAULT 'active'
                CHECK (status IN ('active', 'completed', 'cancelled')),
    enrolled_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    completed_at TEXT
);

CREATE TABLE IF NOT EXISTS certificates (
    id            INTEGER PRIMARY KEY,
    student_id    INTEGER NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    course_id     INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
    enrollment_id INTEGER REFERENCES enrollments(id) ON DELETE SET NULL,
    number        TEXT NOT NULL UNIQUE,
    issued_at     TEXT NOT NULL,
    manager_id    INTEGER REFERENCES managers(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS notifications (
    id                    INTEGER PRIMARY KEY,
    course_id             INTEGER REFERENCES courses(id) ON DELETE SET NULL,
    group_id              INTEGER REFERENCES study_groups(id) ON DELETE SET NULL,
    type                  TEXT NOT NULL
                          CHECK (type IN ('reschedule', 'cancellation', 'other')),
    subject               TEXT NOT NULL,
    body                  TEXT NOT NULL,
    created_by_manager_id INTEGER REFERENCES managers(id) ON DELETE SET NULL,
    created_at            TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS notification_recipients (
    notification_id INTEGER NOT NULL REFERENCES notifications(id) ON DELETE CASCADE,
    student_id      INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    email           TEXT NOT NULL,
    delivery_status TEXT NOT NULL DEFAULT 'queued'
                    CHECK (delivery_status IN ('queued', 'sent', 'failed')),
    sent_at         TEXT,
    PRIMARY KEY (notification_id, student_id)
);

CREATE TABLE IF NOT EXISTS reviews (
    id           INTEGER PRIMARY KEY,
    author_name  TEXT NOT NULL,
    course_id    INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    rating       INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    text         TEXT NOT NULL,
    is_published INTEGER NOT NULL DEFAULT 1 CHECK (is_published IN (0, 1)),
    created_at   TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_applications_created_at ON applications (created_at);
CREATE INDEX IF NOT EXISTS idx_applications_status ON applications (status);
CREATE INDEX IF NOT EXISTS idx_applications_course ON applications (course_id);
CREATE INDEX IF NOT EXISTS idx_payments_client ON payments (client_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_student ON enrollments (student_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_group ON enrollments (group_id);
CREATE INDEX IF NOT EXISTS idx_study_groups_course ON study_groups (course_id);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON notifications (created_at);
