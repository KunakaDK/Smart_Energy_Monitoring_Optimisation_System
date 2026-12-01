"""Unit tests for the MQTT-to-SQLite pipeline (no broker needed)."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from collector import DataCollector
from database import DatabaseManager

READING = {"voltage": 230.5, "current": 1.2, "power": 276.6, "humidity": 45.0, "temperature": 22.5}


@pytest.fixture
def db(tmp_path) -> DatabaseManager:
    manager = DatabaseManager(str(tmp_path / "sub" / "energy.db"))
    manager.setup_database()
    return manager


def rows(db: DatabaseManager) -> list[tuple]:
    with sqlite3.connect(db.db_path) as conn:
        return conn.execute(
            "SELECT voltage, current, power, humidity, temperature, device_id FROM sensor_data"
        ).fetchall()


def test_setup_creates_parent_folder_and_table(db):
    assert Path(db.db_path).exists()
    assert rows(db) == []


def test_insert_stores_all_fields_with_default_device(db):
    assert db.insert_data(READING) is True
    assert rows(db) == [(230.5, 1.2, 276.6, 45.0, 22.5, "esp32_01")]


def test_missing_fields_are_stored_as_null(db):
    db.insert_data({"voltage": 5.0})
    assert rows(db) == [(5.0, None, None, None, None, "esp32_01")]


def test_collector_stores_valid_message(db):
    collector = DataCollector(db=db)
    collector.on_message(None, None, SimpleNamespace(payload=json.dumps(READING).encode()))
    assert len(rows(db)) == 1


@pytest.mark.parametrize("payload", [b"not json", b"[1, 2, 3]", b"\xff\xfe"])
def test_collector_ignores_malformed_messages(db, payload):
    collector = DataCollector(db=db)
    collector.on_message(None, None, SimpleNamespace(payload=payload))
    assert rows(db) == []


def test_collector_subscribes_on_successful_connect(db):
    collector = DataCollector(db=db)
    subscribed = []
    collector.on_connect(SimpleNamespace(subscribe=subscribed.append), None, None, 0)
    assert subscribed == [collector.config.MQTT_TOPIC]
