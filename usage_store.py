import os
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.getenv("ANALYZER_DB_PATH", "analyzer_data.sqlite3")

def _connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS api_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            model TEXT NOT NULL,
            input_tokens INTEGER NOT NULL,
            output_tokens INTEGER NOT NULL
        )
    """)
    return conn

def record_usage(model: str, input_tokens: int, output_tokens: int):
    with _connect() as conn:
        conn.execute(
            "INSERT INTO api_usage(created_at, model, input_tokens, output_tokens) VALUES (?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), model, input_tokens, output_tokens),
        )

def usage_summary():
    with _connect() as conn:
        row = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(input_tokens), 0), COALESCE(SUM(output_tokens), 0) FROM api_usage"
        ).fetchone()
    return {
        "api_calls": row[0],
        "input_tokens": row[1],
        "output_tokens": row[2],
        "currency_cost": None,
        "note": "Token totals are recorded. Add current model pricing separately to calculate currency cost.",
    }
