import paho.mqtt.client as mqtt
import json

test_data = {
    "voltage": 230.5, "current": 1.2, "power": 276.6,
    "humidity": 45.0, "temperature": 22.5
}

client = mqtt.Client()
client.connect("localhost", 1883, 60)
client.publish("semos/data", json.dumps(test_data))
print("Test data sent successfully")
client.disconnect()