#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "HX711.h"

// ===== Konfigurasi Perangkat & Kalibrasi =====
#define DEVICE_ID "SS-TPS3R-01"
#define SITE_ID "TPS3R-01"

// Wokwi HX711 5kg menghasilkan raw ~2100 pada beban 5 kg -> ~420.0 per kg.
// Pada hardware fisik, kalibrasi ulang dengan beban standar sebelum operasional.
#define CALIBRATION_FACTOR 420.0f

// Faktor konversi prototipe: 1 kg di load cell mini = 100 kg di TPS3R.
#define SCALE_FACTOR 100.0f

// ===== Pin Mapping (sesuai diagram.json) =====
#define HX711_DT_PIN 16
#define HX711_SCK_PIN 4
#define OLED_SDA_PIN 21
#define OLED_SCL_PIN 22

#define BTN_ORGANIK_PIN 25
#define BTN_ANORGANIK_PIN 26
#define BTN_RESIDU_PIN 27
#define BTN_KIRIM_PIN 14
#define LED_STATUS_PIN 2

// ===== Konfigurasi WiFi & MQTT =====
const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";
const char* MQTT_BROKER = "broker.hivemq.com";
const int MQTT_PORT = 1883;
const char* TOPIC_WEIGHT = "sigap-kel7-its/tps3r/TPS3R-01/weight";
const char* TOPIC_STATUS = "sigap-kel7-its/tps3r/TPS3R-01/status";

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define BUFFER_CAPACITY 20

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);
HX711 scale;
WiFiClient wifiClient;
PubSubClient mqttClient(wifiClient);

struct BufferedReading {
  char category[16];
  float weightRawKg;
  float weightKg;
  unsigned long seq;
  unsigned long uptimeMs;
};

BufferedReading ringBuffer[BUFFER_CAPACITY];
int bufHead = 0;
int bufTail = 0;
int bufCount = 0;

const char* categories[] = {"organik", "anorganik", "residu"};
int selectedCatIdx = 0;
unsigned long seqCounter = 0;

float currentRawKg = 0.0f;
unsigned long lastWeightReadMs = 0;
unsigned long lastHeartbeatMs = 0;
unsigned long lastReconnectMs = 0;
unsigned long lastDisplayMs = 0;
unsigned long lastBtnMs = 0;
unsigned long lastWifiBeginMs = 0;
bool wifiBegun = false;
bool wifiReportedConnected = false;
String lastActionMsg = "Siap";

void pushBuffer(const char* cat, float rawKg, float scaledKg, unsigned long seq, unsigned long upMs) {
  if (bufCount == BUFFER_CAPACITY) {
    // Timpa data tertua bila buffer penuh
    bufHead = (bufHead + 1) % BUFFER_CAPACITY;
    bufCount--;
  }
  strncpy(ringBuffer[bufTail].category, cat, sizeof(ringBuffer[bufTail].category) - 1);
  ringBuffer[bufTail].category[sizeof(ringBuffer[bufTail].category) - 1] = '\0';
  ringBuffer[bufTail].weightRawKg = rawKg;
  ringBuffer[bufTail].weightKg = scaledKg;
  ringBuffer[bufTail].seq = seq;
  ringBuffer[bufTail].uptimeMs = upMs;
  bufTail = (bufTail + 1) % BUFFER_CAPACITY;
  bufCount++;
}

bool publishWeightPayload(const char* cat, float rawKg, float scaledKg, unsigned long seq, unsigned long upMs) {
  if (!mqttClient.connected()) return false;

  JsonDocument doc;
  doc["device_id"] = DEVICE_ID;
  doc["site_id"] = SITE_ID;
  doc["category"] = cat;
  doc["weight_raw_kg"] = roundf(rawKg * 1000.0f) / 1000.0f;
  doc["weight_kg"] = roundf(scaledKg * 100.0f) / 100.0f;
  doc["seq"] = seq;
  doc["uptime_ms"] = upMs;

  char payload[256];
  size_t len = serializeJson(doc, payload, sizeof(payload));
  // Catatan: PubSubClient::publish() menggunakan QoS 0 secara bawaan untuk publish.
  bool ok = mqttClient.publish(TOPIC_WEIGHT, (const uint8_t*)payload, len, false);
  if (ok) {
    Serial.print("[MQTT] Terkirim weight: ");
    Serial.println(payload);
  }
  return ok;
}

void flushBuffer() {
  while (bufCount > 0 && mqttClient.connected()) {
    BufferedReading& item = ringBuffer[bufHead];
    if (publishWeightPayload(item.category, item.weightRawKg, item.weightKg, item.seq, item.uptimeMs)) {
      bufHead = (bufHead + 1) % BUFFER_CAPACITY;
      bufCount--;
      delay(80);
    } else {
      break;
    }
  }
}

void publishHeartbeat() {
  if (!mqttClient.connected()) return;

  JsonDocument doc;
  doc["device_id"] = DEVICE_ID;
  doc["site_id"] = SITE_ID;
  doc["rssi"] = WiFi.RSSI();
  doc["buffered"] = bufCount;
  doc["uptime_ms"] = millis();

  char payload[192];
  serializeJson(doc, payload, sizeof(payload));
  if (mqttClient.publish(TOPIC_STATUS, payload)) {
    Serial.print("[MQTT] Heartbeat: ");
    Serial.println(payload);
  }
}

void connectWiFi(bool blocking) {
  if (WiFi.status() == WL_CONNECTED) {
    if (!wifiReportedConnected) {
      Serial.print("WiFi terhubung, IP: ");
      Serial.println(WiFi.localIP());
      wifiReportedConnected = true;
    }
    return;
  }

  wifiReportedConnected = false;
  if (!wifiBegun || millis() - lastWifiBeginMs > 30000) {
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASS, 6);
    wifiBegun = true;
    lastWifiBeginMs = millis();
    Serial.print("Menghubungkan WiFi ");
    Serial.println(WIFI_SSID);
  }

  if (blocking) {
    unsigned long start = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - start < 20000) {
      delay(250);
      Serial.print(".");
    }
    Serial.println();
    if (WiFi.status() == WL_CONNECTED) {
      Serial.print("WiFi terhubung, IP: ");
      Serial.println(WiFi.localIP());
      wifiReportedConnected = true;
    }
  }
}

void tryReconnectMqtt() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi(false);
    return;
  }
  if (!wifiReportedConnected) {
    Serial.print("WiFi terhubung, IP: ");
    Serial.println(WiFi.localIP());
    wifiReportedConnected = true;
  }
  if (mqttClient.connected()) return;

  unsigned long now = millis();
  if (now - lastReconnectMs < 4000) return;
  lastReconnectMs = now;

  String clientId = "sigap-kel7-tps3r01-" + String((uint32_t)esp_random(), HEX);
  Serial.print("Menghubungkan MQTT sebagai ");
  Serial.println(clientId);

  if (mqttClient.connect(clientId.c_str())) {
    Serial.println("MQTT terhubung!");
    digitalWrite(LED_STATUS_PIN, HIGH);
    flushBuffer();
    publishHeartbeat();
  } else {
    Serial.print("MQTT gagal, rc=");
    Serial.println(mqttClient.state());
    digitalWrite(LED_STATUS_PIN, LOW);
  }
}

// Tata letak OLED 128x64: bilah status, angka besar, tiga tab kategori.
void drawCentered(const char* text, int cx, int y) {
  display.setCursor(cx - (int)strlen(text) * 3, y);
  display.print(text);
}

void updateDisplay() {
  display.clearDisplay();
  display.setTextSize(1);

  // Bilah atas
  display.fillRoundRect(0, 0, 128, 11, 3, SSD1306_WHITE);
  display.setTextColor(SSD1306_BLACK);
  display.setCursor(3, 2);
  display.print("SIGAP");
  display.setCursor(44, 2);
  display.print(WiFi.status() == WL_CONNECTED ? "WiFi" : "----");
  display.setCursor(74, 2);
  display.print(mqttClient.connected() ? "MQTT" : "----");
  display.setCursor(104, 2);
  display.print("B");
  display.print(bufCount);

  // Berat berskala, rata tengah
  char weight[10];
  dtostrf(currentRawKg * SCALE_FACTOR, 1, 1, weight);
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(3);
  int width = (int)strlen(weight) * 18;
  display.setCursor((116 - width) / 2, 15);
  display.print(weight);
  display.setTextSize(1);
  display.print("kg");

  // Pesan aksi terakhir
  drawCentered(lastActionMsg.c_str(), 64, 40);

  // Tab kategori, yang aktif diblok
  const char* tabs[] = {"ORG", "ANORG", "RESIDU"};
  for (int i = 0; i < 3; i++) {
    int x = i * 43;
    if (i == selectedCatIdx) {
      display.fillRoundRect(x, 52, 42, 12, 4, SSD1306_WHITE);
      display.setTextColor(SSD1306_BLACK);
    } else {
      display.drawRoundRect(x, 52, 42, 12, 4, SSD1306_WHITE);
      display.setTextColor(SSD1306_WHITE);
    }
    drawCentered(tabs[i], x + 21, 54);
  }
  display.display();
}

void handleSendButton() {
  float avgRaw = 0.0f;
  if (scale.is_ready()) {
    avgRaw = scale.get_units(10);
    if (avgRaw < 0.0f) avgRaw = 0.0f;
  } else {
    avgRaw = currentRawKg;
  }
  currentRawKg = avgRaw;
  float scaledKg = avgRaw * SCALE_FACTOR;
  seqCounter++;

  const char* cat = categories[selectedCatIdx];
  if (mqttClient.connected() && publishWeightPayload(cat, avgRaw, scaledKg, seqCounter, millis())) {
    lastActionMsg = "Terkirim #" + String(seqCounter);
  } else {
    pushBuffer(cat, avgRaw, scaledKg, seqCounter, millis());
    lastActionMsg = "Buffer (" + String(bufCount) + ")";
    Serial.println("[BUFFER] MQTT putus, data disimpan di ring buffer RAM");
  }
  updateDisplay();
}

void setup() {
  Serial.begin(115200);

  pinMode(BTN_ORGANIK_PIN, INPUT_PULLUP);
  pinMode(BTN_ANORGANIK_PIN, INPUT_PULLUP);
  pinMode(BTN_RESIDU_PIN, INPUT_PULLUP);
  pinMode(BTN_KIRIM_PIN, INPUT_PULLUP);
  pinMode(LED_STATUS_PIN, OUTPUT);
  digitalWrite(LED_STATUS_PIN, LOW);

  Wire.begin(OLED_SDA_PIN, OLED_SCL_PIN);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED SSD1306 tidak ditemukan!");
  } else {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 20);
    display.println("SIGAP Sampah");
    display.println("Inisialisasi...");
    display.display();
  }

  scale.begin(HX711_DT_PIN, HX711_SCK_PIN);
  scale.set_scale(CALIBRATION_FACTOR);
  scale.tare();

  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  mqttClient.setBufferSize(512);

  connectWiFi(true);
  tryReconnectMqtt();
  updateDisplay();
}

void loop() {
  if (!mqttClient.connected()) {
    digitalWrite(LED_STATUS_PIN, LOW);
    tryReconnectMqtt();
  } else {
    digitalWrite(LED_STATUS_PIN, HIGH);
    mqttClient.loop();
    if (bufCount > 0) {
      flushBuffer();
    }
  }

  unsigned long now = millis();

  // Baca tombol dengan debounce sederhana
  if (now - lastBtnMs > 220) {
    if (digitalRead(BTN_ORGANIK_PIN) == LOW) {
      selectedCatIdx = 0;
      lastActionMsg = "Pilih: organik";
      lastBtnMs = now;
      updateDisplay();
    } else if (digitalRead(BTN_ANORGANIK_PIN) == LOW) {
      selectedCatIdx = 1;
      lastActionMsg = "Pilih: anorganik";
      lastBtnMs = now;
      updateDisplay();
    } else if (digitalRead(BTN_RESIDU_PIN) == LOW) {
      selectedCatIdx = 2;
      lastActionMsg = "Pilih: residu";
      lastBtnMs = now;
      updateDisplay();
    } else if (digitalRead(BTN_KIRIM_PIN) == LOW) {
      lastBtnMs = now;
      handleSendButton();
    }
  }

  // Perbarui pembacaan sensor tiap 500 ms
  if (now - lastWeightReadMs > 500) {
    lastWeightReadMs = now;
    if (scale.is_ready()) {
      float reading = scale.get_units(3);
      if (reading < 0.0f) reading = 0.0f;
      currentRawKg = reading;
    }
  }

  // Heartbeat setiap 15 detik
  if (now - lastHeartbeatMs >= 15000) {
    lastHeartbeatMs = now;
    publishHeartbeat();
  }

  // Segarkan OLED tiap 600 ms
  if (now - lastDisplayMs >= 600) {
    lastDisplayMs = now;
    updateDisplay();
  }
}
