"""
SQLite database access layer.
Provides connection handling, schema initialization, and CRUD helpers
used by the agents, Streamlit pages, and analytics module.
"""
import sqlite3
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import DB_PATH, SCHEMA_PATH, KB_PATH, DEPT_MAP_PATH


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(seed: bool = True):
    """Create tables from schema.sql and optionally seed demo data."""
    conn = get_connection()
    with open(SCHEMA_PATH, "r") as f:
        conn.executescript(f.read())
    conn.commit()

    if seed:
        _seed_departments(conn)
        _seed_knowledge_base(conn)
        _seed_customers(conn)
    conn.close()


def _seed_departments(conn):
    depts = ["Billing Team", "Technical Team", "Customer Success",
              "Sales", "Refund Team", "Admin Team"]
    for d in depts:
        conn.execute(
            "INSERT OR IGNORE INTO departments (name) VALUES (?)", (d,)
        )
    conn.commit()


def _seed_customers(conn):
    demo_customers = [
        ("CUST-1001", "Ananya Rao", "ananya@example.com", 1),
        ("CUST-1002", "James Carter", "james@example.com", 1),
        ("CUST-2001", "Priya Singh", "priya@example.com", 0),
        ("CUST-2002", "Miguel Alvarez", "miguel@example.com", 0),
    ]
    for c in demo_customers:
        conn.execute(
            "INSERT OR IGNORE INTO customers (customer_id, name, email, is_vip) VALUES (?, ?, ?, ?)",
            c,
        )
    conn.commit()


def _seed_knowledge_base(conn):
    if not KB_PATH.exists():
        return
    existing = conn.execute("SELECT COUNT(*) c FROM knowledge_base").fetchone()["c"]
    if existing > 0:
        return
    with open(KB_PATH, "r") as f:
        articles = json.load(f)
    for a in articles:
        conn.execute(
            "INSERT INTO knowledge_base (title, content, category) VALUES (?, ?, ?)",
            (a["title"], a["content"], a.get("category", "General")),
        )
    conn.commit()


def insert_ticket(ticket: dict):
    conn = get_connection()
    conn.execute(
        """INSERT INTO tickets
           (ticket_id, customer_id, subject, message, category, priority,
            sentiment, status, assigned_team, confidence, escalated,
            escalation_reason, kb_reference, created_date, updated_date)
           VALUES (:ticket_id, :customer_id, :subject, :message, :category,
                   :priority, :sentiment, :status, :assigned_team, :confidence,
                   :escalated, :escalation_reason, :kb_reference, :created_date,
                   :updated_date)""",
        ticket,
    )
    conn.commit()
    conn.close()


def update_ticket_status(ticket_id: str, status: str):
    conn = get_connection()
    resolved = "datetime('now')" if status in ("Resolved", "Closed") else "resolved_date"
    conn.execute(
        f"UPDATE tickets SET status = ?, updated_date = datetime('now'), "
        f"resolved_date = {resolved} WHERE ticket_id = ?",
        (status, ticket_id),
    )
    conn.commit()
    conn.close()


def insert_response(ticket_id: str, channel: str, text: str):
    conn = get_connection()
    conn.execute(
        "INSERT INTO responses (ticket_id, channel, generated_text) VALUES (?, ?, ?)",
        (ticket_id, channel, text),
    )
    conn.commit()
    conn.close()


def log_event(ticket_id: str, event: str, detail: str = ""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO analytics_log (ticket_id, event, detail) VALUES (?, ?, ?)",
        (ticket_id, event, detail),
    )
    conn.commit()
    conn.close()


def fetch_all_tickets():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM tickets ORDER BY created_date DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def fetch_ticket(ticket_id: str):
    conn = get_connection()
    row = conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def fetch_customer(customer_id: str):
    conn = get_connection()
    row = conn.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def fetch_knowledge_base():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM knowledge_base").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def next_ticket_id():
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) c FROM tickets").fetchone()
    conn.close()
    n = row["c"] + 1
    return f"TCK-{datetime.now().strftime('%Y%m')}-{n:04d}"
