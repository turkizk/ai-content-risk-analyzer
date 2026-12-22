import hashlib
import json
import os
import sqlite3
import time

DB_PATH = os.getenv("ANALYZER_DB_PATH", "analyzer_data.sqlite3")
TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "604800"))

def _connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS result_cache (
            cache_key TEXT PRIMARY KEY,
            result_json TEXT NOT NULL,
            created_at INTEGER NOT NULL
        )
    """)
    return conn

def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def get_cached(text: str):
    key = _hash(text)
    now = int(time.time())
    with _connect() as conn:
        row = conn.execute(
            "SELECT result_json, created_at FROM result_cache WHERE cache_key = ?",
            (key,),
        ).fetchone()
        if row is None:
            return None
        if now - row[1] > TTL_SECONDS:
            conn.execute("DELETE FROM result_cache WHERE cache_key = ?", (key,))
            return None
        return json.loads(row[0])

def set_cached(text: str, result: dict):
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO result_cache(cache_key, result_json, created_at) VALUES (?, ?, ?)",
            (_hash(text), json.dumps(result, ensure_ascii=False), int(time.time())),
        )
