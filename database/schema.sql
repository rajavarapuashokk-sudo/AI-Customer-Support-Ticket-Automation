-- AI Customer Support Ticket Automation — SQLite schema

CREATE TABLE IF NOT EXISTS customers (
    customer_id     TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    email           TEXT,
    is_vip          INTEGER DEFAULT 0,
    created_at      TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS departments (
    department_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT UNIQUE NOT NULL,
    description     TEXT
);

CREATE TABLE IF NOT EXISTS tickets (
    ticket_id       TEXT PRIMARY KEY,
    customer_id     TEXT NOT NULL,
    subject         TEXT NOT NULL,
    message         TEXT NOT NULL,
    category        TEXT,
    priority        TEXT,
    sentiment       TEXT,
    status          TEXT DEFAULT 'Open',
    assigned_team   TEXT,
    confidence      REAL,
    escalated       INTEGER DEFAULT 0,
    escalation_reason TEXT,
    kb_reference    TEXT,
    created_date    TEXT DEFAULT (datetime('now')),
    updated_date    TEXT DEFAULT (datetime('now')),
    resolved_date   TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS responses (
    response_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id       TEXT NOT NULL,
    channel         TEXT DEFAULT 'Email',
    generated_text  TEXT NOT NULL,
    created_at      TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
);

CREATE TABLE IF NOT EXISTS knowledge_base (
    kb_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    content         TEXT NOT NULL,
    category        TEXT
);

CREATE TABLE IF NOT EXISTS analytics_log (
    log_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id       TEXT,
    event           TEXT,
    detail          TEXT,
    logged_at       TEXT DEFAULT (datetime('now'))
);
