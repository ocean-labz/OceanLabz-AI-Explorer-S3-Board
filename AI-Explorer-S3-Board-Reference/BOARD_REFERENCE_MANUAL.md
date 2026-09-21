# OceanLabz AI Explorer S3 Board Reference Manual

**Document revision:** 1.0.0-draft
**Board covered:** OceanLabz AI Explorer S3, base model
**Repository PCB identification:** Custom PCB v1.0
**Audit date:** 2026-08-07

> This manual consolidates repository evidence. It is not a substitute for a schematic, PCB drawing, or manufacturer component datasheets, none of which were provided. Values marked **Conflicting** or **Documented** require appropriate engineering verification before production use.

## 1. Product Overview

The OceanLabz AI Explorer S3 is documented as an ESP32-S3 development board for camera, audio, storage, display, wireless, and AI-oriented applications. The base board is described as using an ESP32-S3-WROOM-1-N16R8 module with integrated flash and PSRAM.

The repository demonstrates basic USB serial use, an addressable RGB LED, I2S microphone input, I2S speaker output, microSD access, camera capture/streaming, external OLED and TFT displays, Wi-Fi, and cloud-assisted voice workflows.

The planned AI Explorer S3 Pro is a different board and is outside this manual.

## 2. Key Features

| Feature | Value | Evidence status |
|---|---|---|
| MCU/module | ESP32-S3-WROOM-1-N16R8 | Documented |
| CPU | Dual-core Xtensa LX7, up to 240 MHz, vector instructions | Documented |
| Internal SRAM | 512 KB | Documented |
| Flash | 16 MB Quad SPI | Documented; runtime examples inspect flash |
| PSRAM | 8 MB Octal/OPI PSRAM | Documented; examples allocate PSRAM |
| Wireless | 2.4 GHz Wi-Fi 4, 802.11 b/g/n; Bluetooth 5.0 LE | Documented |
| USB | USB Type-C; native USB CDC and USB Serial/JTAG described | Documented; examples use serial |
| RGB LED | One WS2812B-compatible LED on GPIO14 | Implemented |
| Microphone | INMP441 I2S microphone | Implemented pin use |
| Speaker output | MAX98357A I2S amplifier to SPK+/SPK- | Implemented pin use |
| Storage | microSD via SD_MMC, implemented in 1-bit mode | Implemented |
| Camera | OV2640/OV3660/OV5640 claimed via 24-pin FPC | Conflicting pin documentation |
| OLED | External 128 x 64 SSD1306-class I2C display | Implemented example |
| TFT | External ST7735 128 x 160 example; ILI9341 also claimed elsewhere | Conflicting documentation |
| Nominal dimensions | 60 mm x 40 mm | Documented only |

## 3. Technical Specifications

| Category | Specification |
|---|---|
| Board name | OceanLabz AI Explorer S3 Board |
| Base PCB revision | Custom PCB v1.0 (repository claim) |
| Logic voltage | 3.3 V is used by display wiring guides; complete I/O limits are not specified |
| USB input | 5 V through USB Type-C (repository claim) |
| VIN input | 5 V VIN (repository claim) |
| 3.3 V regulation | LDO stated; regulator identity and ratings are not specified |
| Claimed supply capacity | Root documentation claims a 3 A rail; test conditions and applicable rail are not specified |
| Operating temperature | **Not specified in the provided documentation** |
| Storage temperature | **Not specified in the provided documentation** |
| Board mass | **Not specified in the provided documentation** |
| Mounting geometry | **Not specified in the provided documentation** |
| Compliance/certification | **Not specified in the provided documentation** |
| Warranty/lifecycle status | **Not specified in the provided documentation** |

## 4. ESP32-S3 SoC and Module

The repository identifies the fitted module as ESP32-S3-WROOM-1-N16R8. The suffix is presented as 16 MB flash and 8 MB PSRAM. The documented processor is a dual-core Xtensa LX7 running at up to 240 MHz with vector extensions.

Other ESP32-S3 capabilities may exist at the silicon level, but only board-level functions represented in this repository are described here. Module antenna type, antenna keep-out implementation, and module ordering code visible on a production board require physical inspection.

## 5. Board Pin Assignment

### 5.1 High-confidence implemented assignments

| Function | Signal | GPIO | Notes |
|---|---|---:|---|
| RGB LED | Data | 14 | One WS2812B-compatible LED; GRB, 800 kHz in examples |
| Microphone | WS/LRCLK | 39 | INMP441, I2S port 0 |
| Microphone | SCK/BCLK | 40 | INMP441, I2S port 0 |
| Microphone | SD/DOUT | 41 | INMP441 input to MCU |
| Speaker amplifier | LRCK/WS | 21 | MAX98357A, I2S port 1 |
| Speaker amplifier | BCLK | 48 | MAX98357A, I2S port 1 |
| Speaker amplifier | DIN | 47 | MCU output to amplifier |
| SD_MMC | CMD | 3 | 1-bit mode |
| SD_MMC | CLK | 2 | 1-bit mode |
| SD_MMC | D0 | 46 | 1-bit mode |
| OLED I2C | SDA | 43 | External OLED example |
| OLED I2C | SCL | 44 | External OLED example |
| BOOT | Download/trigger input | 0 | Used as active-low capture trigger |

### 5.2 TFT assignments

The repository contains two incompatible TFT data/clock mappings. The dedicated ST7735 sketch and its guide explicitly report the following as working:

| TFT signal | Working-example GPIO | Header/API claim |
|---|---:|---:|
| BL | 42 | 42 |
| MOSI | **43** | **44** |
| SCLK/CLK | **44** | **43** |
| DC | 38 | 38 |
| RST | 1 | 1 |
| CS | 45 | 45 |
| MISO | Not used (`-1`) | Not defined |

Use of GPIO43 as MOSI and GPIO44 as SCLK has the strongest execution evidence. PCB continuity verification is required before treating either map as authoritative.

### 5.3 Camera assignments

The central pin header and all three camera implementations consistently use this mapping:

| Camera signal | GPIO | Camera configuration field |
|---|---:|---|
| PWDN | Not connected (`-1`) | `pin_pwdn` |
| RESET | Not connected (`-1`) | `pin_reset` |
| XCLK | 15 | `pin_xclk` |
| PCLK | 13 | `pin_pclk` |
| VSYNC | 6 | `pin_vsync` |
| HREF | 7 | `pin_href` |
| SIOD/SDA | 4 | `pin_sccb_sda` |
| SIOC/SCL | 5 | `pin_sccb_scl` |
| D0/Y2 | 11 | `pin_d0` |
| D1/Y3 | 9 | `pin_d1` |
| D2/Y4 | 8 | `pin_d2` |
| D3/Y5 | 10 | `pin_d3` |
| D4/Y6 | 12 | `pin_d4` |
| D5/Y7 | 18 | `pin_d5` |
| D6/Y8 | 17 | `pin_d6` |
| D7/Y9 | 16 | `pin_d7` |

The camera guide and API reference instead assign Y9..Y2 to GPIO6..13, VSYNC to GPIO14, HREF to GPIO16, and PCLK to GPIO17. That alternative conflicts with every camera sketch and the central header. The FPC connector pin order is **Not specified in the provided documentation**.

## 6. Power Architecture

Repository prose claims operation from USB Type-C 5 V or a 5 V VIN input, with an onboard 3.3 V LDO. A root-level claim also refers to a 3 A rail. No schematic, regulator part number, copper/current analysis, efficiency curve, dropout specification, protection topology, or test report is included.

| Power item | Status |
|---|---|
| USB-C nominal input | 5 V, documented |
| VIN nominal input | 5 V, documented |
| MCU/peripheral logic rail | 3.3 V, documented by wiring guides |
| Simultaneous USB and VIN behavior | **Not specified in the provided documentation** |
| Reverse-polarity protection | **Not specified in the provided documentation** |
| Input overvoltage protection | **Not specified in the provided documentation** |
| 3.3 V rail tolerance/current | **Not specified in the provided documentation** |
| Power-switching/ideal-diode topology | **Not specified in the provided documentation** |

Do not apply voltages outside the explicitly documented nominal inputs without a schematic or board-level verification.

## 7. Battery and Charging

**Conflicting repository claims:** the root README describes Li-Po/Li-Ion battery charging, while the base-versus-Pro comparison says the base board has **no charger** and assigns IP5306 charging/power management to the planned Pro model.

Therefore, charger presence, battery connector polarity, valid battery chemistry, cell count, charge current, termination behavior, protection, power-path behavior, and fuel-gauge capability are all **Not specified in the provided documentation**.

Do not connect or charge a battery until the actual board is inspected and the power circuit is identified.

## 8. USB, Programming, and Boot Control

The repository documents a USB Type-C connector used for power and programming, native USB CDC, and USB Serial/JTAG. Examples use 115200 baud for monitoring.

Normal programming flow:

1. Use a data-capable USB Type-C cable.
2. Select `ESP32S3 Dev Module` if no custom board package is installed.
3. Enable USB CDC on boot.
4. Select the detected COM/TTY port.
5. Upload the sketch.

Manual download mode:

1. Hold BOOT.
2. Press and release RESET.
3. Release BOOT.
4. Start the upload.

BOOT is implemented as GPIO0 in the camera capture example. RESET is documented as a physical control, but its circuit and signal routing are **Not specified in the provided documentation**. The presence of a CP210x USB-UART bridge is not established; generic CP210x driver advice in example troubleshooting must not be interpreted as proof that the board contains one.

## 9. Display Interfaces

### 9.1 I2C OLED

The implemented OLED example uses an external 128 x 64 SSD1306 display:

| OLED pin | Connection |
|---|---|
| SDA | GPIO43 |
| SCL | GPIO44 |
| VCC | 3.3 V |
| GND | GND |
| Address | 0x3C in code; 0x3D documented as an alternative |
| Reset | Not connected (`-1`) in example |

Adafruit SSD1306 and Adafruit GFX are used. SH1106 compatibility is claimed in prose but not demonstrated by the included sketch.

### 9.2 SPI TFT

The implemented display is an external 1.8-inch ST7735, 128 x 160, described as a blue-tab variant. The sketch uses:

- Adafruit ST7735 and Adafruit GFX
- FSPI (`SPIClass(FSPI)`)
- `INITR_BLACKTAB`
- Rotation 1
- MOSI GPIO43 and SCLK GPIO44
- No MISO

Other documents mention ILI9341 240 x 320 and TFT_eSPI, but no viewfinder sketch exists and the current ST7735 guide reports a TFT_eSPI `StoreProhibited` failure. Treat ILI9341/viewfinder support as documented intent, not an implemented reference design.

### 9.3 Display resource conflict

GPIO43 and GPIO44 are used by both the OLED and TFT examples with different bus protocols. The repository instructs users not to connect both displays simultaneously. Electrical multiplexing or bus coexistence support is **Not specified in the provided documentation**.

## 10. Camera Interface

The repository claims support for OV2640, OV3660, and OV5640 modules through a 24-pin FPC connector. Implemented examples default to OV2640 and use a 20 MHz XCLK, SCCB control, and an 8-bit parallel DVP data path.

The guide says ribbon contacts face down/toward the board. Connector manufacturer, part number, pitch, pin-1 location, contact-side convention, supply rails, and exact compatible camera flex assembly are **Not specified in the provided documentation**.

Camera examples use JPEG capture, streaming, and SD storage. They prefer PSRAM frame buffers and larger frame sizes when PSRAM is available. One test sketch contains a reduced-resolution DRAM fallback, so the blanket prose claim that PSRAM is always mandatory is too strong. PSRAM remains required by the documented recommended configuration and higher-buffer modes.

## 11. Audio Subsystem

### 11.1 Microphone input

The onboard microphone is identified as an INMP441 digital I2S microphone.

| Parameter | Implemented value |
|---|---|
| I2S controller | Port 0 |
| WS/LRCLK | GPIO39 |
| BCLK/SCK | GPIO40 |
| Data input | GPIO41 |
| Basic example rate | 16 kHz |
| Frame width | 32-bit frame carrying 24-bit microphone data |
| Channel selection | Left channel in examples |

Sensitivity, SNR, frequency response, acoustic port geometry, and actual microphone orientation are repository claims or **Not specified in the provided documentation** because no component datasheet or board drawing is included.

### 11.2 Speaker output

The board is described as containing a MAX98357A I2S amplifier connected to an external speaker terminal.

| Parameter | Implemented value |
|---|---|
| I2S controller | Port 1 |
| LRCK/WS | GPIO21 |
| BCLK | GPIO48 |
| Data output | GPIO47 |
| Basic example rate | 44.1 kHz |
| Basic sample width | 16-bit |
| Output terminals | SPK+ and SPK- |
| Recommended speaker in repository | 4-8 ohm, 3-5 W depending on source |

The output is a bridged amplifier output; do not assume either speaker terminal is ground. Actual output power depends on supply, load, thermal conditions, and the fitted IC. Those limits are not verified by bundled data.

The distinct I2S ports permit examples to configure microphone and speaker buses concurrently, subject to driver compatibility and application resource limits.

## 12. microSD Storage

The implemented storage interface is SD_MMC in **1-bit mode**:

| Signal | GPIO |
|---|---:|
| CMD | 3 |
| CLK | 2 |
| D0 | 46 |
| D1-D3 | Not available according to the storage guide |

All storage and camera-plus-storage implementations call the pin-setting API and mount with one-bit mode enabled. References to a four-bit interface in the root and storage guide headings are inconsistent with code and the documented absence of D1-D3.

FAT32 is consistently used in examples. exFAT support is claimed in the storage guide but is not demonstrated. Supported capacity, sustained throughput, card-detect switch, write-protect handling, pull-ups, and maximum clock are **Not specified in the provided documentation** or not verified by included test results.

## 13. Buttons, Touch, and User Controls

| Control | Known behavior |
|---|---|
| BOOT | GPIO0; used for download mode and as an active-low application trigger |
| RESET | Restarts board; electrical implementation not documented |
| Other buttons | **Not specified in the provided documentation** |
| Capacitive touch controls | **Not specified in the provided documentation** |
| Switches/jumpers | **Not specified in the provided documentation** |

Using BOOT in an application must account for GPIO0 boot-strapping behavior.

## 14. Status LED

One onboard WS2812B/NeoPixel-compatible RGB LED is implemented on GPIO14. Examples use GRB byte order and 800 kHz signaling through Adafruit NeoPixel. The LED supply voltage, series resistor, power budget, and logic-level translation are **Not specified in the provided documentation**.

An older variant description claims GPIO14 is shared with camera VSYNC. That conflicts with all implemented camera maps, which use GPIO6 for VSYNC. Physical verification is required before simultaneous camera and LED use is guaranteed.

## 15. Communication Interfaces

| Interface | Repository status |
|---|---|
| Wi-Fi | 2.4 GHz, IEEE 802.11 b/g/n documented and used by examples |
| Bluetooth | Bluetooth 5.0 LE documented; no dedicated BLE example included |
| USB CDC | Documented and used for serial monitoring |
| USB Serial/JTAG | Documented at module/board level |
| I2C | OLED example on GPIO43/44 |
| SPI | TFT example on FSPI with disputed GPIO43/44 assignment |
| I2S | Microphone on port 0; speaker on port 1 |
| SD_MMC | One-bit bus on GPIO3/2/46 |
| Camera SCCB/DVP | Implemented, but connector map conflicts with prose |
| UART header | **Not specified in the provided documentation** |
| CAN/TWAI connector | **Not specified in the provided documentation** |
| Ethernet | **Not specified in the provided documentation** |

Wireless range and throughput figures in prose are not validated by repository test reports.

## 16. Memory and Storage Configuration

| Resource | Repository value |
|---|---|
| Internal SRAM | 512 KB |
| Flash | 16 MB |
| PSRAM | 8 MB OPI |
| Recommended partition | `16M Flash (3M APP/9.9MB FATFS)` in getting-started material |
| Alternate partition | Voice-assistant guide uses `Huge APP (3MB No OTA/1MB SPIFFS)` |

Partition choice is application-dependent. The repository does not define a custom partition CSV or production flash layout. PSRAM should be set to OPI PSRAM for camera and memory-heavy examples.

## 17. Peripheral Sharing and Restrictions

- GPIO43 and GPIO44 are shared by the external OLED and TFT examples.
- TFT signal direction on GPIO43/44 is disputed.
- GPIO14 LED/camera sharing is claimed only by conflicting older prose.
- GPIO0 is both BOOT strap and an application button.
- Camera and SD can run together in the provided capture example using the implemented maps.
- Microphone and speaker use separate I2S controllers in examples.
- Camera use consumes many GPIOs and substantial memory.
- Pin electrical limits, startup states, pull resistors, and exposed header availability are **Not specified in the provided documentation**.

## 18. External Wiring Summary

### OLED

```text
AI Explorer S3        OLED
GPIO43  ------------  SDA
GPIO44  ------------  SCL
3.3V    ------------  VCC
GND     ------------  GND
```

### ST7735 TFT (working example)

```text
AI Explorer S3        ST7735
GPIO42  ------------  BL
GPIO43  ------------  MOSI
GPIO44  ------------  CLK
GPIO38  ------------  DC
GPIO1   ------------  RST
GPIO45  ------------  CS
3.3V    ------------  VCC
GND     ------------  GND
```

### Speaker

```text
Board SPK+  --------  Speaker +
Board SPK-  --------  Speaker -
```

Do not connect SPK- to ground unless the fitted amplifier circuit is independently verified to permit it.

Camera and microSD are described as board connectors rather than loose GPIO wiring. Their connector-level pin order is **Not specified in the provided documentation**.

## 19. Arduino IDE and ESP32 Core Setup

Recommended repository setup:

| Setting | Value |
|---|---|
| Arduino IDE | 2.x |
| Board | ESP32S3 Dev Module |
| Upload speed | 921600; 115200 fallback |
| USB CDC On Boot | Enabled |
| Flash size | 16 MB (128 Mb) |
| Partition scheme | 16M Flash (3M APP/9.9MB FATFS), unless example requires another layout |
| PSRAM | OPI PSRAM |
| Arduino runs on | Core 1 |
| Events run on | Core 1 |

The ESP32 Boards Manager URL appears in multiple forms. The setup guide and CI use:

```text
https://raw.githubusercontent.com/espressif/arduino-esp32/gh-packages/package_esp32_index.json
```

VS Code settings use:

```text
https://espressif.github.io/arduino-esp32/package_esp32_index.json
```

The root README reportedly uses a different `gh-pages` path. Use an official current Espressif URL and verify it resolves; the repository is internally inconsistent.

## 20. Libraries and Firmware APIs

| Function | Library/API used by implemented examples |
|---|---|
| RGB LED | Adafruit NeoPixel |
| OLED | Adafruit SSD1306, Adafruit GFX |
| ST7735 TFT | Adafruit ST7735, Adafruit GFX, SPI |
| Camera | `esp_camera` / ESP32 Camera |
| microSD | `SD_MMC`, `FS` |
| I2S audio | Legacy `driver/i2s.h` and newer `driver/i2s_std.h`, depending on example |
| Wi-Fi/HTTPS | `WiFi`, `HTTPClient`, `WiFiClientSecure` |
| JSON | ArduinoJson in voice assistant |
| MP3 playback | Bundled patched minimp3 in MP3 player; ESP8266Audio in voice assistant |

The API README lists helper functions such as `initRGB()` and `initCamera()`, but no shared helper library implementing that API is present. Treat those names as planned API documentation.

## 21. Example Inventory

Implemented sketches present in the audited filesystem:

| Group | Example | Status |
|---|---|---|
| Basics | RGB blink/effects | Implemented |
| Basics | Serial system test | Implemented |
| Basics | Hello World | Implemented |
| Display | OLED hello | Implemented |
| Display | TFT graphics | Implemented |
| Display | TFT camera viewfinder | README only; no sketch |
| Audio | Microphone recorder/test | Implemented |
| Audio | Speaker test | Implemented |
| Audio | Voice assistant demo | Implemented, but README diverges materially |
| Storage | SD_MMC card test | Implemented |
| Storage | SD_MMC logger | Implemented |
| Camera | Camera test | Implemented |
| Camera | Camera streaming | Implemented |
| Camera | Camera plus SD capture | Implemented |
| Advanced | MP3/WAV player | Implemented |
| Advanced | Voice recorder | README only; no sketch |
| Advanced | Wi-Fi audio streamer | README only; no sketch |

The examples index describes 17 entries. Only 14 sketch directories contain an `.ino` implementation. A barcode-scanner directory visible in open editor tabs was not present in the saved filesystem during the audit and therefore is not included as repository evidence.

## 22. Configuration and Build Notes

The CI workflow compiles only eight examples, installs TFT_eSPI despite the current TFT sketch using Adafruit ST7735, and permits compile failures with `continue-on-error: true`. Therefore, CI does not establish that all examples compile.

The workflow board configuration selects ESP32-S3, OPI PSRAM, 16 MB flash, and a 16 MB partition scheme. No dedicated installed board variant files such as `pins_arduino.h` or `boards.txt` are present, despite variant documentation referring to them.

The untracked VS Code Arduino configuration contains no board, port, or programmer selection and contributes only a 115200 monitor default.

## 23. Programming and Flash Recovery

For normal upload, use Arduino IDE or Arduino CLI with the settings in Section 19. If the board does not enumerate or upload:

1. Confirm a data-capable USB cable.
2. Try another USB port without a hub.
3. Close other programs holding the serial port.
4. Enter manual download mode with BOOT and RESET.
5. Retry at 115200 baud.
6. Use Espressif `esptool` to identify or erase the ESP32-S3 only when data loss is acceptable.

The repository provides example `esptool` commands but does not include the referenced flashing wrapper scripts or factory firmware binaries. Flash offsets for separate bootloader/partition/application images are **Not specified in the provided documentation**.

## 24. Known Limitations and Unverified Claims

- No schematic, PCB layout, BOM, datasheets, mechanical drawing, or connector drawing is included.
- Camera GPIO mappings conflict.
- TFT MOSI and clock assignments conflict.
- SD is called four-bit in some prose but every implementation is one-bit.
- Battery-charger presence conflicts between base-board documents.
- GPIO14 camera sharing conflicts with implementation.
- TFT library and controller guidance is inconsistent.
- Camera PSRAM requirement is overstated relative to one code fallback.
- Voice-assistant README does not accurately describe the checked-in sketch.
- Several example and tool files referenced by README documents do not exist.
- Electrical performance, wireless range, storage performance, and audio performance claims lack bundled test evidence.
- No touch interface, external sensor, IMU, headphone output, stereo microphone, audio codec, or Pro power-management feature is established for the base board.

## 25. Troubleshooting Matrix

| Symptom | Checks |
|---|---|
| No serial port | Data cable, USB port, BOOT/RESET sequence, USB CDC setting |
| Upload fails | Manual download mode; lower upload speed to 115200 |
| Serial output unreadable | Set monitor to 115200 baud |
| PSRAM unavailable | Select OPI PSRAM and recompile |
| RGB LED dark/wrong color | GPIO14; Adafruit NeoPixel; GRB/800 kHz; brightness |
| OLED initialization fails | SDA43/SCL44, 3.3 V, ground, address 0x3C/0x3D |
| TFT blank | Verify ST7735 controller/init tab and disputed MOSI43/SCLK44 mapping |
| Camera initialization fails | Ribbon orientation, camera model, OPI PSRAM, implemented camera mapping |
| SD mount fails | FAT32, insertion, CMD3/CLK2/D0=46, one-bit mount flag |
| No microphone data | GPIO39/40/41, I2S port 0, channel/bit alignment |
| No speaker audio | GPIO21/48/47, I2S port 1, SPK+/SPK-, valid load |
| Brownout/restart | Verify stable 5 V source and wiring; board rail limits remain unverified |

Advice to add capacitors or use battery power must be evaluated against the actual board circuit; the repository does not provide enough electrical data to prescribe component changes safely.

## 26. Revision and Document Control

| Item | Value |
|---|---|
| Manual revision | 1.0.0-draft |
| Source repository release | v0.1.0 listed as TBD; changelog remains unreleased |
| Base board revision | Custom PCB v1.0, repository claim |
| Pro board | Planned/prototyping custom PCB v1.1; excluded from specifications |
| Hardware revision marking location | **Not specified in the provided documentation** |
| Source commit identifier | **Not specified in the provided documentation** |

This draft should not be promoted to a production datasheet until the physical verification checklist is completed and the resulting authoritative schematic, connector maps, and electrical limits are incorporated.
