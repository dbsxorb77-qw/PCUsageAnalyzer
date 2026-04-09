from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
import csv

from .database import Database


@dataclass
class Summary:
    total_sec: float
    idle_sec: float
    productive_sec: float
    by_app: list[tuple[str, float]]
    by_hour: list[tuple[int, float]]


PRODUCTIVE_KEYWORDS = {
    "code": ["code", "pycharm", "matlab", "jupyter", "terminal", "cmd", "powershell"],
    "browser": ["chrome", "edge", "firefox"],
    "office": ["excel", "powerpoint", "word", "hwp"],
}


def summarize_today(db: Database) -> Summary:
    now = datetime.now()
    start = datetime(now.year, now.month, now.day)
    end = start + timedelta(days=1)
    rows = db.fetch_range(start.timestamp(), end.timestamp())

    total_sec = sum(float(r["duration_sec"]) for r in rows)
    idle_sec = sum(float(r["duration_sec"]) for r in rows if int(r["is_idle"]) == 1)

    app_totals = defaultdict(float)
    hour_totals = defaultdict(float)
    for r in rows:
        app_totals[r["app_name"]] += float(r["duration_sec"])
        hour = datetime.fromtimestamp(float(r["start_ts"])).hour
        hour_totals[hour] += float(r["duration_sec"])

    by_app = sorted(app_totals.items(), key=lambda x: x[1], reverse=True)[:10]
    by_hour = [(h, hour_totals.get(h, 0.0)) for h in range(24)]
    return Summary(total_sec, idle_sec, max(0.0, total_sec - idle_sec), by_app, by_hour)


def export_today_csv(db: Database, out_path: Path) -> Path:
    now = datetime.now()
    start = datetime(now.year, now.month, now.day)
    end = start + timedelta(days=1)
    rows = db.fetch_range(start.timestamp(), end.timestamp())
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["app_name", "window_title", "start_ts", "end_ts", "duration_sec", "is_idle"])
        for r in rows:
            writer.writerow([r["app_name"], r["window_title"], r["start_ts"], r["end_ts"], r["duration_sec"], r["is_idle"]])
    return out_path


def sec_to_hm(sec: float) -> str:
    minutes = int(sec // 60)
    hours, mins = divmod(minutes, 60)
    return f"{hours}h {mins}m"
