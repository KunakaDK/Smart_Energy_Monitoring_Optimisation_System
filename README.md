# SEMOS: Smart Energy Monitoring and Optimisation System

[![CI](https://github.com/KunakaDK/Smart_Energy_Monitoring_Optimisation_System/actions/workflows/ci.yml/badge.svg)](https://github.com/KunakaDK/Smart_Energy_Monitoring_Optimisation_System/actions/workflows/ci.yml)

An IoT energy monitor: an ESP32 measures voltage, current and power (INA219) plus temperature and humidity (DHT11), publishes readings over MQTT, a Python collector stores them in SQLite, and a Streamlit dashboard with login shows live trends.

Team project (4 people), *Sensors and Instrumentation* module, ENSA Tétouan. The presentation (French) is in [`docs/semos_presentation.pdf`](docs/semos_presentation.pdf).

![System architecture](firmware/project_architecture.png)

## Components

```
ESP32 + INA219 + DHT11  ──MQTT "semos/data"──►  Mosquitto  ──►  pipeline/src/collector.py  ──►  SQLite
 (firmware/semos_node)                                                                          │
                                                          dashboard/app.py (Streamlit + login) ◄┘
```

| Folder | Contents |
|---|---|
| `firmware/semos_node/` | ESP32 sketch: INA219 over I²C, DHT11, JSON over MQTT (PubSubClient) |
| `pipeline/` | MQTT collector and SQLite storage, configured by environment variables |
| `dashboard/` | Streamlit dashboard: live voltage, current, power, temperature, humidity; bcrypt login |
| `firmware/*.png` | wiring diagram, architecture and photos of the real setup |

## Running

1. **Broker:** start Mosquitto (`mosquitto -v`).
2. **Firmware:** in `firmware/semos_node/semos_node.ino` set your Wi-Fi SSID and password and the broker's IP (`mqtt_server`), then flash. Libraries: PubSubClient, ArduinoJson, Adafruit INA219, DHT sensor library.
3. **Collector**

   ```bash
   pip install -r pipeline/requirements.txt
   cp pipeline/.env.example pipeline/.env   # optional overrides
   python pipeline/src/collector.py
   python pipeline/scripts/send_test_message.py   # optional end-to-end check
   ```

4. **Dashboard**

   ```bash
   pip install streamlit pandas numpy plotly bcrypt streamlit-autorefresh
   SEMOS_ADMIN_PASSWORD=<choose-one> streamlit run dashboard/app.py
   ```

   The `admin` account is created on first run from `SEMOS_ADMIN_PASSWORD`; there is no default password. The dashboard reads the collector's database (`pipeline/data/energy.db`, override with `SEMOS_DB_PATH`).

## Development

```bash
pip install -r pipeline/requirements.txt pytest ruff
pytest                      # 8 pipeline tests, no broker needed
ruff check . && ruff format --check .
```

The same checks run on every push via GitHub Actions.
