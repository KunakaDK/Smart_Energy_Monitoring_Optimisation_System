import paho.mqtt.client as mqtt
import json
import logging
from config import Config
from database import DatabaseManager

class DataCollector:
    def __init__(self):
        self.config = Config()
        self.db = DatabaseManager()
        self.setup_logging()
        self.db.setup_database()
    
    def setup_logging(self):
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
        self.logger = logging.getLogger(__name__)
    
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.logger.info("Connected to MQTT broker")
            client.subscribe(self.config.MQTT_TOPIC)
    
    def on_message(self, client, userdata, msg):
        try:
            data = json.loads(msg.payload.decode())
            self.logger.info(f"Received: {data}")
            self.db.insert_data(data)
            self.logger.info("Data saved to database")
        except Exception as e:
            self.logger.error(f"Error: {e}")
    
    def start(self):
        client = mqtt.Client()
        client.on_connect = self.on_connect
        client.on_message = self.on_message
        client.connect(self.config.MQTT_BROKER, self.config.MQTT_PORT, 60)
        self.logger.info("Starting MQTT collector...")
        client.loop_forever()

if __name__ == "__main__":
    DataCollector().start()