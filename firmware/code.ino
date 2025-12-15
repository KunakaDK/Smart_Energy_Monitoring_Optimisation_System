#include <Wire.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Adafruit_INA219.h>
#include <DHT.h>

// ================= WIFI =================
const char* ssid = "ssid";
const char* password = "password";


const char* mqtt_server = "pc ip";
const int mqtt_port = 1883;
const char* mqtt_topic = "semos/data";
const char* client_id = "esp32_machine_01";

// ================= PINS =================
#define INA_SDA 4
#define INA_SCL 5
#define DHT_PIN 8
#define DHT_TYPE DHT11

// ================= OBJECTS ==============
WiFiClient espClient;
PubSubClient mqttClient(espClient);
Adafruit_INA219 ina219;
DHT dht(DHT_PIN, DHT_TYPE);

// ================= VARIABLES ============
float busVoltage = 0;
float loadVoltage = 0;
float current_mA = 0;
float power_mW = 0;
float temperature = 0;
float humidity = 0;

// ================= WIFI CONNECT =========
void setupWiFi() {
  Serial.print("Connecting to WiFi");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected");
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());
}

// ================= MQTT CONNECT =========
void reconnectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("Connecting to MQTT...");
    if (mqttClient.connect(client_id)) {
      Serial.println("connected");
    } else {
      Serial.print("failed, rc=");
      Serial.print(mqttClient.state());
      Serial.println(" retrying in 5s");
      delay(5000);
    }
  }
}

// ================= SETUP =================
void setup() {
  Serial.begin(115200);
  delay(1000);

  Wire.begin(INA_SDA, INA_SCL);

  Serial.println("Starting SEMOS ......... ");

  // INA219
  while (!ina219.begin()) {
    Serial.println("INA219 not detected, check wiring...");
    delay(2000);
  }
  Serial.println("INA219 detected!");

  // DHT11
  dht.begin();
  Serial.println("DHT11 initialized");

  // WiFi + MQTT
  setupWiFi();
  mqttClient.setServer(mqtt_server, mqtt_port);

  Serial.println("System ready.............\n");
}

// ================= LOOP =================
void loop() {

  if (!mqttClient.connected()) {
    reconnectMQTT();
  }
  mqttClient.loop();

  // ===== INA219  =====
  float shuntvoltage = ina219.getShuntVoltage_mV();
  busVoltage = ina219.getBusVoltage_V();
  current_mA = ina219.getCurrent_mA();
  power_mW = ina219.getPower_mW();
  loadVoltage = busVoltage + (shuntvoltage / 1000.0);

  // ===== DHT11  =====
  float t = dht.readTemperature();
  float h = dht.readHumidity();
  if (!isnan(t)) temperature = t;
  if (!isnan(h)) humidity = h;

  // ===== SERIAL OUTPUT =====
  Serial.println("==== INA219 ====");
  Serial.print("Voltage: "); Serial.println(loadVoltage);
  Serial.print("Current: "); Serial.println(current_mA);
  Serial.print("Power:   "); Serial.println(power_mW);

  Serial.println("==== DHT11 ====");
  Serial.print("Temp: "); Serial.println(temperature);
  Serial.print("Humi: "); Serial.println(humidity);

  // ===== JSON FOR MQTT =====
  StaticJsonDocument<256> doc;
  doc["voltage"] = loadVoltage;
  doc["current"] = current_mA / 1000.0; // Amps
  doc["power"] = power_mW / 1000.0;     // Watts
  doc["humidity"] = humidity;
  doc["temperature"] = temperature;

  char payload[256];
  serializeJson(doc, payload);

  Serial.print("MQTT TX: ");
  Serial.println(payload);

  mqttClient.publish(mqtt_topic, payload);

  delay(2000);
}
