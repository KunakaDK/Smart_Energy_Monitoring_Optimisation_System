#include <Arduino.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_INA219.h>
#include <DHT.h>
#include <ArduinoJson.h>

// ================= CONFIGURATION =================
// UPDATE THESE WITH YOUR DETAILS
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* mqtt_server = "192.168.x.x"; // Your PC/Broker IP
const int mqtt_port = 1883;
const char* mqtt_topic = "semos/data";
const char* client_id = "esp32_machine_01";

// ================= PIN DEFINITIONS ================
#define DHT_PIN 4
#define DHT_TYPE DHT11

// ESP32 Default I2C Pins: SDA = 21, SCL = 22

// ================= OBJECTS ========================
WiFiClient espClient;
PubSubClient client(espClient);
Adafruit_INA219 ina219; 
DHT dht(DHT_PIN, DHT_TYPE);

unsigned long lastMsg = 0;
const long interval = 5000; 

// ================= DECLARATIONS ===================
void setup_wifi();
void reconnect();

// ================= SETUP ==========================
void setup() {
  Serial.begin(115200);
  
  // 1. Initialize DHT
  dht.begin();
  
  // 2. Initialize INA219
  // Initialize I2C first if using non-default pins, otherwise begin() handles it
  if (!ina219.begin()) {
    Serial.println("CRITICAL ERROR: Failed to find INA219 chip");
    // Don't stop infinite loop, but warn user
  } else {
    Serial.println("INA219 Initialized");
    ina219.setCalibration_32V_2A(); // Adjust based on your shunt/needs
  }
  
  // 3. Setup Network
  setup_wifi();
  client.setServer(mqtt_server, mqtt_port);
}

// ================= LOOP ===========================
void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  unsigned long now = millis();
  if (now - lastMsg > interval) {
    lastMsg = now;
    
    // --- DATA ACQUISITION ---
    
    // Environmental
    float h = dht.readHumidity();
    float t = dht.readTemperature(); 

    // Electrical
    float busvoltage = 0;
    float current_mA = 0;
    float power_mW = 0;
    float loadvoltage = 0;

    // Only read if INA219 is actually connected
    busvoltage = ina219.getBusVoltage_V();
    current_mA = ina219.getCurrent_mA();
    power_mW = ina219.getPower_mW();
    loadvoltage = busvoltage + (ina219.getShuntVoltage_mV() / 1000);
    
    // Unit Conversion for Database (mA -> A, mW -> W)
    float current_A = current_mA / 1000.0; 
    float power_W = power_mW / 1000.0; 

    // Safety check for NaN
    if (isnan(h) || isnan(t)) { h = 0.0; t = 0.0; }

    // --- SERIALIZATION ---
    StaticJsonDocument<256> doc;
    doc["device_id"] = client_id;
    doc["voltage"] = loadvoltage;
    doc["current"] = current_A;
    doc["power"] = power_W;
    doc["humidity"] = h;
    doc["temperature"] = t;

    char buffer[256];
    serializeJson(doc, buffer);

    // --- TRANSMISSION ---
    Serial.print("TX: ");
    Serial.println(buffer);
    client.publish(mqtt_topic, buffer);
  }
}

// ================= HELPERS ========================
void setup_wifi() {
  delay(10);
  Serial.printf("\nConnecting to %s", ssid);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.printf("\nWiFi connected. IP: %s\n", WiFi.localIP().toString().c_str());
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("Attempting MQTT connection...");
    if (client.connect(client_id)) {
      Serial.println("Connected");
    } else {
      Serial.print("Failed, rc=");
      Serial.print(client.state());
      Serial.println(" Retrying in 5s...");
      delay(5000);
    }
  }
}