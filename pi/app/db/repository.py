import sqlite3
import threading
from datetime import datetime, timezone

from .models import Event, Settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp   TEXT NOT NULL,
    distance_cm REAL NOT NULL,
    baseline_cm REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
    id   INTEGER PRIMARY KEY CHECK (id = 1),
    data TEXT NOT NULL
);
"""


class Repository:
    def __init__(self, path: str, max_events: int = 5000):
        self._max_events = max_events
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.executescript(SCHEMA)

    def add_event(self, distance_cm: float, baseline_cm: float) -> Event:
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._lock, self._db:
            cursor = self._db.execute(
                "INSERT INTO events (timestamp, distance_cm, baseline_cm) VALUES (?, ?, ?)",
                (timestamp, round(distance_cm, 1), round(baseline_cm, 1)),
            )
            event_id = cursor.lastrowid
            # Rotación para no llenar la SD.
            self._db.execute("DELETE FROM events WHERE id <= ?", (event_id - self._max_events,))
        return Event(
            id=event_id,
            timestamp=timestamp,
            distance_cm=round(distance_cm, 1),
            baseline_cm=round(baseline_cm, 1),
        )

    def list_events(self, limit: int = 50, before_id: int | None = None) -> list[Event]:
        query = "SELECT * FROM events"
        params: list[int] = []
        if before_id is not None:
            query += " WHERE id < ?"
            params.append(before_id)
        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)
        with self._lock:
            rows = self._db.execute(query, params).fetchall()
        return [Event(**dict(row)) for row in rows]

    def get_settings(self) -> Settings:
        with self._lock:
            row = self._db.execute("SELECT data FROM settings WHERE id = 1").fetchone()
        return Settings.model_validate_json(row["data"]) if row else Settings()

    def save_settings(self, settings: Settings) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT OR REPLACE INTO settings (id, data) VALUES (1, ?)",
                (settings.model_dump_json(),),
            )

    def close(self) -> None:
        self._db.close()
