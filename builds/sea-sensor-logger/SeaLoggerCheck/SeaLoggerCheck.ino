// Stage 1 bench test: GPS position + water temperature over USB serial.
// Board: ESP32-DevKitC V4 (ESP32-WROOM-32), FQBN esp32:esp32:esp32
// Libraries: TinyGPSPlus, OneWire, DallasTemperature (install only after approval).
// Verification: Not run.

#include <TinyGPSPlus.h>
#include <OneWire.h>
#include <DallasTemperature.h>

// ---- Board-specific pins (see ../README.md wiring table) ----
const int GPS_RX_PIN = 16;      // ESP32 receives on GPIO16 <- GPS TX
const int GPS_TX_PIN = 17;      // ESP32 transmits on GPIO17 -> GPS RX (optional)
const uint32_t GPS_BAUD = 9600; // NEO-6M factory default
const int TEMP_PIN = 4;         // DS18B20 data, 4.7k pull-up to 3V3

// ---- Behavior settings ----
const unsigned long REPORT_INTERVAL_MS = 2000;
const unsigned long TEMP_CONVERSION_MS = 750;  // 12-bit DS18B20 worst case

TinyGPSPlus gps;
HardwareSerial gpsSerial(2);
OneWire oneWire(TEMP_PIN);
DallasTemperature tempSensors(&oneWire);

unsigned long lastReportMs = 0;
unsigned long tempRequestedMs = 0;
bool tempPending = false;
float lastTempC = NAN;

void setup() {
  Serial.begin(115200);
  gpsSerial.begin(GPS_BAUD, SERIAL_8N1, GPS_RX_PIN, GPS_TX_PIN);

  tempSensors.begin();
  tempSensors.setWaitForConversion(false);  // keep loop() responsive
  Serial.printf("DS18B20 sensors found: %d\n", tempSensors.getDeviceCount());
  Serial.println("ms,fix,lat,lon,sats,hdop,temp_c,gps_chars");
}

void readGps() {
  while (gpsSerial.available() > 0) {
    gps.encode(gpsSerial.read());
  }
}

void updateTemperature(unsigned long now) {
  if (!tempPending) {
    tempSensors.requestTemperatures();
    tempRequestedMs = now;
    tempPending = true;
  } else if (now - tempRequestedMs >= TEMP_CONVERSION_MS) {
    float t = tempSensors.getTempCByIndex(0);
    lastTempC = (t == DEVICE_DISCONNECTED_C) ? NAN : t;
    tempPending = false;
  }
}

void report(unsigned long now) {
  bool fix = gps.location.isValid() && gps.location.age() < 5000;
  Serial.printf("%lu,%d,", now, fix ? 1 : 0);
  if (fix) {
    Serial.printf("%.6f,%.6f,", gps.location.lat(), gps.location.lng());
  } else {
    Serial.print(",,");
  }
  Serial.printf("%lu,%.1f,", (unsigned long)gps.satellites.value(),
                gps.hdop.isValid() ? gps.hdop.hdop() : NAN);
  if (isnan(lastTempC)) Serial.print("");
  else Serial.printf("%.2f", lastTempC);
  Serial.printf(",%lu\n", (unsigned long)gps.charsProcessed());
}

void loop() {
  unsigned long now = millis();
  readGps();
  updateTemperature(now);
  if (now - lastReportMs >= REPORT_INTERVAL_MS) {
    lastReportMs = now;
    report(now);
  }
}
