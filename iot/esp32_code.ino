#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>

// WiFi credentials (Wokwi default)
const char *ssid = "Wokwi-GUEST";
const char *password = "";

// 🔥 Replace with YOUR ngrok URL
const char *serverURL =
    "https://370a-2400-74e0-0-5421-e919-e2d0-d4e1-2164.ngrok-free.app/predict";

void setup() {
  Serial.begin(115200);

  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\n✅ Connected to WiFi");
}

void loop() {

  // Check WiFi connection
  if (WiFi.status() == WL_CONNECTED) {

    // 🔐 Secure client for HTTPS (ngrok)
    WiFiClientSecure client;
    client.setInsecure();

    HTTPClient http;

    // Start connection
    http.begin(client, serverURL);
    http.addHeader("Content-Type", "application/json");

    // 🌾 Simulated sensor values (Nepal realistic range)
    float temperature = random(200, 350) / 10.0;   // 20–35 °C
    float humidity = random(400, 900) / 10.0;      // 40–90 %
    float rainfall = random(0, 100) / 10.0;        // 0–10 mm
    float soil_moisture = random(150, 500) / 10.0; // 15–50 %

    // 📦 Create JSON data
    StaticJsonDocument<200> doc;
    doc["temperature"] = temperature;
    doc["humidity"] = humidity;
    doc["rainfall"] = rainfall;
    doc["soil_moisture"] = soil_moisture;

    String jsonPayload;
    serializeJson(doc, jsonPayload);

    // 📤 Print data being sent
    Serial.println("\n📤 Sending Data:");
    Serial.println(jsonPayload);

    // 🚀 Send POST request
    int httpResponseCode = http.POST(jsonPayload);

    // 📥 Print response code
    Serial.print("Response Code: ");
    Serial.println(httpResponseCode);

    // 📥 Print response body
    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.println("Response Body:");
      Serial.println(response);
    } else {
      Serial.println("❌ Error sending request");
    }

    // Close connection
    http.end();

  } else {
    Serial.println("❌ WiFi not connected");
  }

  delay(5000); // wait 5 seconds
}