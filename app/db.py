import sqlite3
from pathlib import Path

DB_PATH = Path("data/siem.db")

def get_conn():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            host TEXT,
            category TEXT,
            outcome TEXT,
            user TEXT,
            source_ip TEXT,
            raw TEXT
        )
    """)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_ip_time ON events(source_ip, timestamp)"
    )
    conn.commit()
    conn.close()

def insert_event(event):
    conn = get_conn()
    conn.execute(
        """INSERT INTO events (timestamp, host, category, outcome, user, source_ip, raw)
           VALUES (:timestamp, :host, :category, :outcome, :user, :source_ip, :raw)""",
        event,
    )
    conn.commit()
    conn.close()

def failures_by_ip():
    conn = get_conn()
    rows = conn.execute(
        """SELECT source_ip, COUNT(*) AS total
           FROM events
           WHERE outcome = 'failure'
           GROUP BY source_ip"""
    ).fetchall()
    conn.close()
    return rows

def list_events(limit=50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]