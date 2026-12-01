# MQTT data pipeline

Subscribes to `semos/data`, stores each reading in `data/energy.db` (table `sensor_data`, created on first run).

```bash
pip install -r requirements.txt
python src/collector.py
python scripts/send_test_message.py   # publish one sample reading
python scripts/count_records.py       # show what is stored
```

Configuration: see `.env.example`. Project overview: [`../README.md`](../README.md).
