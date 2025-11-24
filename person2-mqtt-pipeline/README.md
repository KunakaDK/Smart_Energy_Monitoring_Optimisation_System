# MQTT Data Pipeline

## Setup
1. Install: `pip install -r requirements.txt`
2. Start Mosquitto: `mosquitto -v`
3. Run collector: `python src/collector.py`
4. Test: `python tests/test_send.py`

## Database
- File: `data/energy.db`
- Table: `sensor_data`
- Auto-created on first run