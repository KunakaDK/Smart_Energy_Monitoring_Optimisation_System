import sqlite3
import logging
from config import Config

class DatabaseManager:
    def __init__(self):
        self.config = Config()
        self.logger = logging.getLogger(__name__)
    
    def setup_database(self):
        conn = sqlite3.connect(self.config.DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                device_id TEXT DEFAULT 'esp32_01',
                voltage REAL, current REAL, power REAL,
                humidity REAL, temperature REAL
            )
        ''')
        conn.commit()
        conn.close()
    
    def insert_data(self, data):
        conn = sqlite3.connect(self.config.DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO sensor_data (voltage, current, power, humidity, temperature)
            VALUES (?, ?, ?, ?, ?)
        ''', (data.get('voltage'), data.get('current'), data.get('power'),
              data.get('humidity'), data.get('temperature')))
        conn.commit()
        conn.close()
        return True