"""SQLite storage for sensor readings."""

import logging
import sqlite3
from contextlib import closing
from pathlib import Path

from config import Config

FIELDS = ("voltage", "current", "power", "humidity", "temperature")


class DatabaseManager:
    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or Config.DATABASE_URL
        self.logger = logging.getLogger(__name__)

    def setup_database(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sensor_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_id TEXT DEFAULT 'esp32_01',
                    voltage REAL, current REAL, power REAL,
                    humidity REAL, temperature REAL
                )
                """
            )

    def insert_data(self, data: dict) -> bool:
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.execute(
                "INSERT INTO sensor_data (voltage, current, power, humidity, temperature) "
                "VALUES (?, ?, ?, ?, ?)",
                tuple(data.get(f) for f in FIELDS),
            )
        return True
