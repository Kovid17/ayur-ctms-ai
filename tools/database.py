import sqlite3
import json
from datetime import datetime

DB_PATH = "ayur_ctms.db"


def init_db():
    """Creates the audit trail table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            trial_id TEXT,
            module TEXT,
            status TEXT,
            summary TEXT,
            human_signoff TEXT,
            raw_json TEXT
        )
    """)
    conn.commit()
    conn.close()


def log_event(trial_id: str, module: str, status: str, summary: str, raw_data: dict, human_signoff: str = "N/A"):
    """Saves an agent action or clinician sign-off to the database."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO audit_logs (timestamp, trial_id, module, status, summary, human_signoff, raw_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            trial_id,
            module,
            status,
            summary,
            human_signoff,
            json.dumps(raw_data),
        ),
    )
    conn.commit()
    conn.close()


def fetch_logs():
    """Returns all saved audit logs, newest first."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, timestamp, trial_id, module, status, summary, human_signoff FROM audit_logs ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows