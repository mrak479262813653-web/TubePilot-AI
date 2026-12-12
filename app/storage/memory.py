import json
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


class MemoryStore:
    """Small persistent SQLite memory store for tasks and audit events."""

    def __init__(self, db_path: str | None = None):
        configured = db_path or os.getenv("DATABASE_PATH", "data/tubepilot.db")
        self.db_path = Path(configured)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    details TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL,
                    result TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    brain TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat()

    def create_task(self, title, details):
        now = self._now()
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title, details, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (title, details, "created", now, now),
            )
            return cursor.lastrowid

    def update_task(self, task_id, status, result=""):
        with self._connect() as conn:
            conn.execute(
                "UPDATE tasks SET status = ?, result = ?, updated_at = ? WHERE id = ?",
                (status, result, self._now(), task_id),
            )

    def add_event(self, brain, event_type, payload):
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO events (brain, event_type, payload, created_at) VALUES (?, ?, ?, ?)",
                (brain, event_type, json.dumps(payload, ensure_ascii=False), self._now()),
            )

    def recent_tasks(self, limit=20):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(row) for row in rows]

    def recent_events(self, limit=20):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            items = []
            for row in rows:
                item = dict(row)
                item["payload"] = json.loads(item["payload"])
                items.append(item)
            return items
