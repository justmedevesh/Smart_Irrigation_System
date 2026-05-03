/*
  ═══════════════════════════════════════════════════════════
    Smart Irrigation System — ESP32 Sensor Code (Wokwi)
    Reads DHT22 (temp/humidity) + soil moisture sensor
    Sends data to Flask API via HTTP POST
  ═══════════════════════════════════════════════════════════

  Wiring (Wokwi):
    - DHT22: Data → GPIO 15
    - Soil Moisture (Potentiometer): Signal → GPIO 34
    - Rain Sensor (Potentiometer): Signal → GPIO 35
    - LED Green: GPIO 2 (irrigation ON indicator)
    - LED Red: GPIO 4 (irrigation OFF indicator)
*/

#include <ArduinoJson.h>
#include <DHTesp.h>
#include <HTTPClient.h>
#include <WiFi.h>

// ── WiFi Settings (Wokwi uses these automatically) ──────
const char *ssid = "Wokwi-GUEST";
const char *password = "";

// ── Flask API URL ───────────────────────────────────────
// When running locally: use your computer's IP address
// Find it with: ipconfig (Windows) or ifconfig (Mac/Linux)

const char* serverURL = "https://370a-2400-74e0-0-5421-e919-e2d0-d4e1-2164.ngrok-free.app/predict";// ── Pin Definitions ─────────────────────────────────────
#define DHT_PIN 15     // DHT22 data pin
#define SOIL_PIN 34    // Soil moisture (analog)
#define RAIN_PIN 35    // Rain sensor (analog)
#define LED_IRRIGATE 2 // Green LED — irrigation needed
#define LED_OK 4       // Red LED — no irrigation

// ── Sensor Setup ────────────────────────────────────────
DHTesp dht;

// ── Send interval (milliseconds) ────────────────────────
const unsigned long SEND_INTERVAL = 10000; // Send every 10 seconds
unsigned long lastSend = 0;

void setup() {
  Serial.begin(115200);
  Serial.println();
  Serial.println("═══════════════════════════════════════");
  Serial.println("  🌾 Smart Irrigation System — ESP32");
  Serial.println("═══════════════════════════════════════");

  // Setup pins
  pinMode(LED_IRRIGATE, OUTPUT);
  pinMode(LED_OK, OUTPUT);
  digitalWrite(LED_IRRIGATE, LOW);
  digitalWrite(LED_OK, LOW);

  // Setup DHT22
  dht.setup(DHT_PIN, DHTesp::DHT22);
  Serial.println("✅ DHT22 initialized");

  // Connect to WiFi
  Serial.print("📡 Connecting to WiFi");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("✅ Connected! IP: ");
  Serial.println(WiFi.localIP());
  Serial.println();
}

void loop() {
  // Only send data every SEND_INTERVAL milliseconds
  if (millis() - lastSend < SEND_INTERVAL) {
    return;
  }
  lastSend = millis();

  // ── Step 1: Read Sensors ────────────────────────────
  float temperature = dht.getTemperature();
  float humidity = dht.getHumidity();

  // Read analog values (0-4095) and convert to realistic ranges
  int soilRaw = analogRead(SOIL_PIN);
  int rainRaw = analogRead(RAIN_PIN);

  // Convert to meaningful values (Nepal farming context)
  // Soil moisture: 0-4095 → 0-50%
  float soil_moisture = map(soilRaw, 0, 4095, 0, 500) / 10.0;
  // Rainfall: 0-4095 → 0-50mm
  float rainfall = map(rainRaw, 0, 4095, 0, 500) / 10.0;

  // Check for sensor errors
  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("❌ DHT22 read failed!");
    return;
  }

  // ── Step 2: Print Sensor Data ───────────────────────
  Serial.println("─── Sensor Reading ───");
  Serial.print("  🌡️ Temperature : ");
  Serial.print(temperature);
  Serial.println(" °C");
  Serial.print("  💧 Humidity    : ");
  Serial.print(humidity);
  Serial.println(" %");
  Serial.print("  🌧️ Rainfall    : ");
  Serial.print(rainfall);
  Serial.println(" mm");
  Serial.print("  🌱 Soil Moist. : ");
  Serial.print(soil_moisture);
  Serial.println(" %");

  // ── Step 3: Send to Flask API ───────────────────────
  if (WiFi.status() == WL_CONNECTED) {

    WiFiClientSecure client;
    client.setInsecure();

    HTTPClient http;

    http.begin(client, serverURL);
    http.addHeader("Content-Type", "application/json");

    int httpResponseCode = http.POST(jsonData);

    Serial.println("Sent Data:");
    Serial.println(jsonData);
    Serial.print("Response: ");
    Serial.println(httpResponseCode);

    http.end();
}
    // Build JSON payload
    StaticJsonDocument<200> doc;
    doc["temperature"] = temperature;
    doc["humidity"] = humidity;
    doc["rainfall"] = rainfall;
    doc["soil_moisture"] = soil_moisture;

    String jsonPayload;
    serializeJson(doc, jsonPayload);

    Serial.print("  📤 Sending to API... ");

    // Send HTTP POST
    int httpCode = http.POST(jsonPayload);

    if (httpCode > 0) {
      String response = http.getString();
      Serial.println("✅ Response:");

      // Parse response
      StaticJsonDocument<512> resDoc;
      DeserializationError error = deserializeJson(resDoc, response);

      if (!error) {
        int irrigation = resDoc["irrigation"];
        const char *label = resDoc["label"];
        float confidence = resDoc["confidence"];

        Serial.print("  🎯 Prediction : ");
        Serial.println(label);
        Serial.print("  📊 Confidence : ");
        Serial.print(confidence);
        Serial.println(" %");

        // Control LEDs based on prediction
        if (irrigation == 1) {
          digitalWrite(LED_IRRIGATE, HIGH); // Green ON
          digitalWrite(LED_OK, LOW);        // Red OFF
          Serial.println("  💧 LED: IRRIGATION ON (Green)");
        } else {
          digitalWrite(LED_IRRIGATE, LOW); // Green OFF
          digitalWrite(LED_OK, HIGH);      // Red ON
          Serial.println("  ✅ LED: NO IRRIGATION (Red)");
        }
      } else {
        Serial.print("  ❌ JSON parse error: ");
        Serial.println(error.c_str());
      }
    } else {
      Serial.print("❌ HTTP Error: ");
      Serial.println(httpCode);
      // Blink both LEDs to indicate error
      digitalWrite(LED_IRRIGATE, HIGH);
      digitalWrite(LED_OK, HIGH);
      delay(200);
      digitalWrite(LED_IRRIGATE, LOW);
      digitalWrite(LED_OK, LOW);
    }

    http.end();
  } else {
    Serial.println("❌ WiFi disconnected! Reconnecting...");
    WiFi.begin(ssid, password);
  }

  Serial.println();
}
