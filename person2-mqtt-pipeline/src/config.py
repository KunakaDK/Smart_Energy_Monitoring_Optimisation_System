import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

class Config:
    MQTT_BROKER = "localhost"
    MQTT_PORT   = 1883
    MQTT_TOPIC  = "semos/data"

    DATABASE_URL = str(
        Path(__file__).resolve().parent.parent / "data" / "energy.db"
    )

    LOG_LEVEL = "INFO"

