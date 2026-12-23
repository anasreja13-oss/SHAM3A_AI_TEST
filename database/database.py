"""SQLite storage for ideas, videos, attempts, errors and publications."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS challenges(
  fingerprint TEXT PRIMARY KEY, run_id TEXT NOT NULL, type TEXT NOT NULL, bank_id TEXT,
  question TEXT NOT NULL, answer TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS videos(
  run_id TEXT PRIMARY KEY, day TEXT NOT NULL, format TEXT, type TEXT, idea TEXT, script TEXT,
  status TEXT NOT NULL, video_id TEXT, result TEXT, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS errors(
  id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, stage TEXT, message TEXT, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events(
  id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, status TEXT, at TEXT NOT NULL);
"""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Database:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    def close(self):
        self.conn.commit()
        self.conn.close()

    def video(self, run_id):
        row = self.conn.execute("SELECT * FROM videos WHERE run_id=?", (run_id,)).fetchone()
        return dict(row) if row else None

    def set_video(self, run_id, day, status, **fields):
        allowed = {"format", "type", "idea", "script", "video_id", "result"}
        if set(fields) - allowed:
            raise ValueError("unknown column")
        with self.conn:
            self.conn.execute("INSERT OR IGNORE INTO videos(run_id,day,status,updated_at) VALUES(?,?,?,?)",
                              (run_id, day, status, now()))
            columns = {"status": status, "updated_at": now(), **fields}
            assignments = ",".join(f"{c}=?" for c in columns)
            self.conn.execute(f"UPDATE videos SET {assignments} WHERE run_id=?", (*columns.values(), run_id))
            self.conn.execute("INSERT INTO events(run_id,status,at) VALUES(?,?,?)", (run_id, status, now()))

    def seen(self):
        rows = self.conn.execute("SELECT fingerprint, bank_id FROM challenges").fetchall()
        return {r["fingerprint"] for r in rows}, {r["bank_id"] for r in rows if r["bank_id"]}

    def add_challenges(self, run_id, challenges):
        with self.conn:
            for ch in challenges:
                self.conn.execute("INSERT OR IGNORE INTO challenges VALUES(?,?,?,?,?,?,?)",
                                  (ch["fingerprint"], run_id, ch["type"], ch["data"].get("bank_id"),
                                   ch["question"], ch["answer"], now()))

    def log_error(self, run_id, stage, message):
        with self.conn:
            self.conn.execute("INSERT INTO errors(run_id,stage,message,at) VALUES(?,?,?,?)",
                              (run_id, stage, message[:2000], now()))

    def last_published(self):
        row = self.conn.execute(
            "SELECT * FROM videos WHERE status='published' ORDER BY day DESC LIMIT 1").fetchone()
        return dict(row) if row else None


def dump_json(value):
    return json.dumps(value, ensure_ascii=False)
