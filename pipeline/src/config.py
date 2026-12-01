"""Pipeline configuration, read from environment variables or pipeline/.env."""

import os
from pathlib import Path

from dotenv import load_dotenv

PIPELINE_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PIPELINE_ROOT / ".env")


class Config:
    MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
    MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
    MQTT_TOPIC = os.getenv("MQTT_TOPIC", "semos/data")
    DATABASE_URL = os.getenv("DATABASE_URL", str(PIPELINE_ROOT / "data" / "energy.db"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
