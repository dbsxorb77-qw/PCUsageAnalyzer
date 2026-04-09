from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

APP_DIR = Path.home() / ".pc_usage_analyzer"
DB_PATH = APP_DIR / "usage.db"


@dataclass
class UsageRow:
    app_name: str
    window_title: str
    start_ts: float
    end_ts: float
    duration_sec: float
    is_idle: int


class Database:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        APP_DIR.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self._ensure_schema()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_schema(self) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS usage_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_name TEXT NOT NULL,
                    window_title TEXT NOT NULL,
                    start_ts REAL NOT NULL,
                    end_ts REAL NOT NULL,
                    duration_sec REAL NOT NULL,
                    is_idle INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_usage_time
                ON usage_log(start_ts, end_ts)
                """
            )

    def insert_usage(self, row: UsageRow) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO usage_log(app_name, window_title, start_ts, end_ts, duration_sec, is_idle)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    row.app_name,
                    row.window_title,
                    row.start_ts,
                    row.end_ts,
                    row.duration_sec,
                    row.is_idle,
                ),
            )

    def fetch_range(self, start_ts: float, end_ts: float) -> list[sqlite3.Row]:
        with self.connect() as conn:
            cur = conn.execute(
                """
                SELECT * FROM usage_log
                WHERE end_ts >= ? AND start_ts <= ?
                ORDER BY start_ts ASC
                """,
                (start_ts, end_ts),
            )
            return list(cur.fetchall())
