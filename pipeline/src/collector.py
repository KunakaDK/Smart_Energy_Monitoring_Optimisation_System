"""MQTT collector: subscribes to ESP32 telemetry and stores each reading in SQLite."""

import json
import logging

import paho.mqtt.client as mqtt

from config import Config
from database import DatabaseManager


class DataCollector:
    def __init__(self, db: DatabaseManager | None = None):
        self.config = Config()
        logging.basicConfig(level=self.config.LOG_LEVEL, format="%(asctime)s - %(message)s")
        self.logger = logging.getLogger(__name__)
        self.db = db or DatabaseManager()
        self.db.setup_database()

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.logger.info("Connected to MQTT broker")
            client.subscribe(self.config.MQTT_TOPIC)
            self.logger.info("Subscribed to %s", self.config.MQTT_TOPIC)
        else:
            self.logger.error("MQTT connection failed (code %s)", rc)

    def on_message(self, client, userdata, msg):
        try:
            data = json.loads(msg.payload.decode())
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.logger.warning("Ignoring malformed payload: %r", msg.payload[:80])
            return
        if not isinstance(data, dict):
            self.logger.warning("Ignoring non-object payload: %r", data)
            return
        self.db.insert_data(data)
        self.logger.info("Saved reading: %s", data)

    def start(self):
        client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION1)
        client.on_connect = self.on_connect
        client.on_message = self.on_message
        client.connect(self.config.MQTT_BROKER, self.config.MQTT_PORT, 60)
        self.logger.info("Starting MQTT collector...")
        client.loop_forever()


if __name__ == "__main__":
    DataCollector().start()
