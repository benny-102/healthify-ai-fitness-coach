# storage/database.py

import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("healthify.db")


# -----------------------------
# Connection
# -----------------------------
def get_connection():
    return sqlite3.connect(DB_PATH)


# -----------------------------
# Init DB
# -----------------------------
def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # User state table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        phone TEXT PRIMARY KEY,
        stage TEXT,
        has_greeted INTEGER,
        goal TEXT,
        lifestyle TEXT,
        diet TEXT,
        email TEXT,
        updated_at TEXT
    )
    """)

    # Message log table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone TEXT,
        role TEXT,
        content TEXT,
        timestamp TEXT
    )
    """)

    conn.commit()
    conn.close()


# -----------------------------
# User helpers
# -----------------------------
def get_user(phone):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE phone = ?", (phone,))
    row = cur.fetchone()
    conn.close()
    return row


def upsert_user(phone, **fields):
    conn = get_connection()
    cur = conn.cursor()

    existing = get_user(phone)

    if existing:
        updates = ", ".join([f"{k}=?" for k in fields])
        values = list(fields.values())

        cur.execute(
            f"""
            UPDATE users
            SET {updates}, updated_at=?
            WHERE phone=?
            """,
            values + [datetime.utcnow().isoformat(), phone]
        )
    else:
        cur.execute("""
        INSERT INTO users (phone, stage, has_greeted, updated_at)
        VALUES (?, 'INTRO', 0, ?)
        """, (phone, datetime.utcnow().isoformat()))

    conn.commit()
    conn.close()


def reset_user(phone):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE phone = ?", (phone,))
    conn.commit()
    conn.close()


# -----------------------------
# Message memory
# -----------------------------
def save_message(phone, role, content):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO messages (phone, role, content, timestamp)
        VALUES (?, ?, ?, ?)
    """, (phone, role, content, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def get_recent_messages(phone, limit=6):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT role, content
        FROM messages
        WHERE phone = ?
        ORDER BY id DESC
        LIMIT ?
    """, (phone, limit))

    rows = cur.fetchall()
    conn.close()

    # Oldest → newest (LLM-friendly)
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]