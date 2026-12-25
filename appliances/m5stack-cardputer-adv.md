# M5Stack Cardputer-Adv

- **Homebox Entity ID**: `9f03cf5b-15ab-4fc9-b847-e677ae1797c2`
- **Manufacturer**: M5Stack
- **Covered Models**: `K132-Adv`
- **Manual Part Number**: Sch_M5CardputerAdv v1.0 (2025-06-20, 4 pages) / M5Stack Docs K132-Adv
- **Manual Attachment**: Stored in Homebox entity and locally at `images/processed/M5Stack_Cardputer_Adv_Manual.pdf`

---

## Specifications

| Spec | Value |
|---|---|
| **Capacity** | Stamp-S3A (ESP32-S3FN8 Xtensa 32-bit LX7 dual-core 240 MHz, 8 MB Flash), microSD slot; 1.14" ST7789V2 LCD (240x135 px); 56-key (4x14, 160 gf) keyboard (TCA8418RTWR); ES8311 audio codec, 65 dB SNR MEMS mic, NS4150B amp + 1W 8-ohm speaker, 3.5 mm jack; BMI270 6-axis IMU; IR emitter (G44); HY2.0-4P Grove + EXT 2.54-14P Cap-Bus; 1500 mAh Li-ion battery (changed from 1750 mAh on 2026-07-13); 0-40°C; current at 4.2V: 0.23 uA standby (OFF), 120.2 mA operating, 132.3 mA Wi-Fi, 154.6 mA BLE |
| **Dimensions** | 84.0 x 54.0 x 19.6 mm (Package: 145.7 x 95.0 x 20.7 mm) |
| **Weight** | 81.0 g (Gross: 98.5 g) |

---

## Part & Accessory Numbers

- Core Module: Stamp-S3A (ESP32-S3FN8, 8 MB Flash, Wi-Fi/BLE; supports Arduino, UiFlow2, ESP-IDF, PlatformIO)
- Display & RGB LED Pins: ST7789V2 LCD (G38 DISP_BL / RGB LED PWR_EN, G33 RST, G34 RS, G35 DAT, G36 SCK, G37 CS)
- Audio Subsystem: ES8311 codec (I2C G8 SDA / G9 SCL, I2S G41 SCLK / G46 ASDOUT / G43 LRCK / G42 DSDIN), NS4150B amp + 1W 8-ohm speaker, 65 dB SNR MEMS mic, 3.5 mm audio jack
- Input & Sensors: 56-key keyboard via TCA8418RTWR (G8 SDA, G9 SCL, G11 INT); BMI270 6-axis IMU (G8 SDA, G9 SCL); IR TX emitter (G44); Battery ADC (G10)
- Storage & Expansion: microSD (G12 CS, G14 MOSI, G40 CLK, G39 MISO); HY2.0-4P Grove PORT.CUSTOM (GND, 5V, G2 Yellow, G1 White); EXT 2.54-14P Cap-Bus (1:G3 RESET, 2:5VIN, 3:G4 INT, 4:GND, 5:G6 BUSY, 6:5VOUT, 7:G40 SCK, 8:G8 SDA, 9:G14 MOSI, 10:G9 SCL, 11:G39 MISO, 12:G13 UART_TX, 13:G5 CS, 14:G15 UART_RX)
- Power & Mounting ICs (v1.0 schematic): TP4057 battery charger, SY7088 5V boost, SY8089 3.3V buck; magnetic back, LEGO-compatible holes, lanyard hole
- Official Docs & Files: https://docs.m5stack.com/en/core/Cardputer-Adv | Stamp-S3A Schematic: https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/1150/Sch_StampS3_v0.3.3.pdf | Model Size PDF: https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/1178/K132-Adv-cardputer-ADV.pdf | Driver Library: https://github.com/m5stack/M5Cardputer

---

## Error Codes & Diagnostics

| Code | Meaning | Action |
|---|---|---|
| `Download Mode (Flashing)` | Entering ESP32-S3 USB bootloader to flash firmware. | Set side power switch to OFF, press and hold G0 button while connecting USB Type-C data cable to computer, then release G0 after power-on. |
| `RGB LED Not Lighting` | Stamp-S3A uses an independent electronic power switch for the RGB LED shared with display backlight. | Set GPIO38 (PWR_EN) HIGH in software before controlling the RGB LED. |
| `Not Charging` | Battery does not charge when side power switch is OFF. | Switch the side power switch to ON when charging Cardputer-Adv via USB Type-C. |
| `No Speaker Audio` | Internal NS4150B speaker amplifier is automatically disabled when a 3.5 mm plug is inserted. | Unplug headphones or audio cable from the 3.5 mm audio jack to re-enable the internal 1W speaker. |
| `EXT 2.54-14P Cap-Bus Safety` | Cap expansion connector does not support hot-swapping and reuses shared SPI/I2C pins. | Power off Cardputer-Adv before inserting or removing a Cap module; check the specific Cap product page for chip-select and POWER_EN pin reuse. |
| `Battery Capacity Revision` | Hardware updated on 2026-07-13 from 1750 mAh to 1500 mAh. | Account for 1500 mAh capacity on post-2026-07-13 units when estimating battery life or reading battery voltage via ADC on G10. |
