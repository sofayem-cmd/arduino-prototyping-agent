# Sea sensor logger (stage 1: GPS + water temperature)

Goal: a low-cost, USB-powered logger that tags seawater readings with GPS so the data can later train an anomaly model (pollution, oil, leaks, buried metal pipe). Possible later home: a 3D-printed catamaran.

Status: **Not run.** Nothing compiled, simulated, or bench-tested. User has no hardware yet. Budget ≤ $40, seawater.

## What each goal can realistically use
Cheap sensors measure clues, not "toxins" directly. The AI learns what normal looks like and flags outliers.

| Goal | Clue | Candidate sensor | Stage |
|---|---|---|---|
| Location for every reading | Lat/lon, time | NEO-6M GPS module | 1 |
| Pollution / leak plumes | Water temperature | DS18B20 waterproof probe | 1 |
| Logging for AI training | CSV on card | microSD SPI module | 2 |
| Pollution, runoff, oil | Cloudiness | Analog turbidity sensor | 3 |
| Oil | Fluorescence under UV | UV LED + light sensor (DIY, needs design) | 4 |
| Abandoned steel pipes | Magnetic anomaly | Magnetometer breakout | 4 |
| Salinity / leak plumes | Conductivity | Seawater-range EC probe (likely over budget) | later |

Seawater note: hobby "TDS" sensors are made for drinking-water ranges and are not expected to read seawater; confirm any conductivity probe's range covers seawater before buying. Stainless probes corrode in seawater over time; rinse in fresh water after use.

## Stage 1 parts (prices are rough marketplace estimates, check listings)
| Part | Notes | Est. |
|---|---|---|
| ESP32-DevKitC V4 or clone with ESP32-WROOM-32 | Must say WROOM-32, not WROVER (WROVER uses GPIO16/17) | $5–8 |
| GY-NEO6MV2 (NEO-6M) GPS with patch antenna | Needs open sky for a fix | $5–9 |
| DS18B20 waterproof probe, 3-wire | Check its wire colors in the listing | $2–4 |
| 4.7 kΩ resistor | DS18B20 data pull-up | <$1 |
| Breadboard + male-male / male-female jumpers | | $4–6 |
| USB data cable for the board's port | Charge-only cables won't work | have? |
| Stage 2: microSD SPI module + card | Check if the module needs 5 V (many have a regulator) | $2–4 |

Estimated stage 1–2 total: about $20–30, leaving room for a turbidity sensor in stage 3.

## Stage 1 wiring (power off while wiring)
| ESP32 label | Module pin | Voltage | Purpose |
|---|---|---|---|
| 3V3 | GPS VCC | 3.3 V | GPS power (confirm your module's VCC range) |
| GND | GPS GND | 0 V | Common ground |
| GPIO16 | GPS TX | 3.3 V logic | GPS data into ESP32 (UART2 RX) |
| GPIO17 | GPS RX | 3.3 V logic | Optional, for GPS config later |
| 3V3 | DS18B20 VDD | 3.3 V | Probe power |
| GND | DS18B20 GND | 0 V | Common ground |
| GPIO4 | DS18B20 DQ (data) | 3.3 V logic | 4.7 kΩ from GPIO4 to 3V3 |

Stage 2 SD (planned): GPIO18 SCK, GPIO19 MISO, GPIO23 MOSI, GPIO5 CS. Later analog sensors go on ADC1 pins (GPIO32–39) because ADC2 is unavailable while Wi-Fi runs. Check analog output voltage: the ESP32 must not see more than 3.3 V.

## Compile (after the user approves installing tools)
Core: Espressif arduino-esp32. Libraries: TinyGPSPlus, OneWire, DallasTemperature.
```sh
arduino-cli compile --fqbn esp32:esp32:esp32 SeaLoggerCheck
```
Record CLI, core and library versions here after the first compile. Upload only after approval.

## Expected bench observations
| Setup | Action | Expected | Observed | Status |
|---|---|---|---|---|
| USB, Serial Monitor 115200 | Boot | `DS18B20 sensors found: 1`, then a CSV row every 2 s | | Not run |
| Indoors | Wait 30 s | `gps_chars` climbing (GPS talking), `fix` = 0 | | Not run |
| Near a window / outside | Wait up to a few minutes | `fix` = 1, lat/lon filled | | Not run |
| Probe in cup of water | Add warm water | `temp_c` rises within seconds | | Not run |
| Unplug probe data wire | Watch | `temp_c` goes blank, no crash | | Not run |

If `gps_chars` stays 0: check TX→GPIO16, common ground, baud 9600.

## Next step
Stage 2: add microSD logging of the same CSV, then a short walk or boat ride to collect a first dataset.

## Sources
- [ESP32-DevKitC V4 user guide (Espressif)](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/hw-reference/esp32/get-started-devkitc.html)
- [Arduino-ESP32 docs (Espressif)](https://docs.espressif.com/projects/arduino-esp32/en/latest/)
- [DS18B20 datasheet (Analog Devices)](https://www.analog.com/en/products/ds18b20.html)
- [u-blox NEO-6 product page](https://www.u-blox.com/en/product/neo-6-series)
- [TinyGPSPlus](https://github.com/mikalhart/TinyGPSPlus), [OneWire](https://github.com/PaulStoffregen/OneWire), [DallasTemperature](https://github.com/milesburton/Arduino-Temperature-Control-Library)
