# Source Traceability and Conflict Register

**Scope:** OceanLabz AI Explorer S3 base board only
**Audit date:** 2026-08-07

## 1. Evidence Hierarchy

The manual applies this order when repository sources disagree:

1. Repeated executable implementation in sketches and central pin definitions
2. Build/configuration files that are actually used by CI or setup instructions
3. Peripheral guides that describe tested behavior
4. Root and index README prose
5. Planned, placeholder, or Pro-variant material

Executable code establishes what the example attempts to configure. It does not prove the physical PCB routing or component population. Physical claims remain provisional without a schematic or continuity test.

## 2. High-Confidence Matrix

| Topic | Consolidated value | Evidence | Confidence |
|---|---|---|---|
| MCU module | ESP32-S3-WROOM-1-N16R8 | Root README, base variant README, examples | High/documented |
| Flash | 16 MB | Root README, setup configuration, serial-test documentation | High |
| PSRAM | 8 MB OPI | Root README, setup configuration, memory-heavy examples | High |
| CPU | Dual-core LX7, 240 MHz | Root README and examples | Medium/documented |
| RGB LED | GPIO14; WS2812B/NeoPixel; GRB; 800 kHz | Central header, blink sketch, voice sketch | High/implemented |
| INMP441 | WS39, SCK40, SD41; I2S port 0 | Central header, mic sketch, voice sketch | High/implemented |
| MAX98357A | LRCK21, BCLK48, DIN47; I2S port 1 | Central header, speaker sketch, audio sketches | High/implemented |
| SD_MMC | CMD3, CLK2, D0=46; one-bit mode | Central header and every SD implementation | High/implemented |
| OLED | SDA38, SCL42, 128x64, address 0x3C | OLED sketch and guide | High/example |
| BOOT | GPIO0 | Camera capture sketch and upload guides | High/implemented |
| USB monitor | 115200 baud | Upload guide, examples, VS Code config | High |
| FPC camera presence | 24-pin connector claimed | Camera guide and camera examples | Medium/documented |

## 3. Conflicts

### 3.1 Camera pin map

**Implementation map:** central header plus camera test, streaming, and SD capture sketches use XCLK15, SCCB4/5, data 11/9/8/10/12/18/17/16, VSYNC6, HREF7, PCLK13.

**Conflicting prose/API map:** camera guide and API reference use Y9..Y2 on GPIO6..13, VSYNC14, HREF16, and PCLK17.

**Manual treatment:** the implementation map is shown as the working-example map, while the alternate map is explicitly recorded as conflicting. Confirm with schematic/continuity test.

### 3.2 TFT MOSI and clock

**Resolved (this revision):** the canonical mapping is BL=44, MOSI=42, CLK=38, DC=1, RST=43, CS=45, defined in `tools/pin_configuration/pins_ai_explorer_s3.h` and used consistently by all sketches and guides.

**Earlier conflict (obsolete):** header/API materials claimed MOSI44/CLK43 while the dedicated ST7735 sketch claimed MOSI43/SCLK44. Both older mappings have been removed from the repository.

**Manual treatment:** the canonical map is authoritative. Confirm at the connector and PCB traces.

### 3.3 SD bus width

**Conflicting prose:** root and storage headings refer to 4-bit SD_MMC.

**Implementation:** every SD sketch calls `SD_MMC.setPins(SD_CLK, SD_CMD, SD_D0)` and mounts with the one-bit flag. The storage guide says D1-D3 are unavailable.

**Manual treatment:** 1-bit mode is the only implemented mode.

### 3.4 Battery charger

**Root claim:** Li-Po/Li-Ion charging is described.

**Base/Pro comparison:** base board is described as having no charger; IP5306 is assigned to planned Pro hardware.

**Manual treatment:** charger presence and all battery specifications are unspecified pending physical inspection.

### 3.5 GPIO14 and camera VSYNC

**Variant prose:** RGB GPIO14 is said to be shared with camera VSYNC.

**Implementation:** camera VSYNC is GPIO6 in the central header and three camera sketches; GPIO14 is the RGB LED.

**Manual treatment:** implementation evidence is recorded, conflict remains open.

### 3.6 TFT library/controller

**Examples index/API/older viewfinder guide:** TFT_eSPI and ILI9341 are mentioned.

**Current graphics example:** Adafruit ST7735, 1.8-inch 128x160, with a report that TFT_eSPI caused `StoreProhibited`.

**Manual treatment:** only the checked-in ST7735 graphics sketch is treated as implemented.

### 3.7 Camera PSRAM requirement

**Guide prose:** PSRAM is described as an absolute requirement.

**Camera test implementation:** a DRAM fallback exists with reduced frame size.

**Manual treatment:** OPI PSRAM is recommended and required for high-memory modes, but the absolute claim is qualified.

### 3.8 Arduino Boards Manager URL

The setup guide and CI use the `gh-packages` URL. VS Code settings use the Espressif GitHub Pages URL. The root README reportedly uses a different `gh-pages` path. The manual records all variants and recommends verifying the current official URL.

### 3.9 Voice-assistant guide versus sketch

The guide describes PSRAM-only audio buffers and a shared TLS flow, while the checked-in sketch records to SD, uses ElevenLabs first with OpenAI fallback, and records for six seconds. The guide also lists dependencies and partition settings that do not exactly match the implementation. The manual treats the sketch as implementation evidence and the guide as a workflow description requiring correction.

## 4. Unsupported or Missing Source Claims

The following repository references were not present as saved files during the audit:

- Board variant files such as `pins_arduino.h` and `board.txt`
- Board-test `.ino` files referenced by the board-test README
- Flashing wrapper scripts referenced by the flashing-helper README
- Factory firmware and release tool binaries
- Camera viewfinder `.ino` referenced by its README
- Voice recorder `.ino` referenced by its README
- Wi-Fi audio streamer `.ino` referenced by its README

A barcode-scanner directory was visible in open editor tabs but was not present in the saved filesystem inventory or `rg --files` output during this audit. It is therefore excluded from technical conclusions.

## 5. Missing Datasheet Inputs

The repository contains no populated files under the intended asset directories beyond `.gitkeep` placeholders. The following are absent:

- Board schematic
- PCB layout or netlist
- Component datasheets
- Connector pinout drawings
- Camera FPC pin-1 diagram
- Mechanical drawing and mounting-hole dimensions
- Board photographs or annotated silkscreen image
- Power measurements and rail-current tests
- USB/ESD/compliance test reports
- Environmental ratings
- Manufacturing BOM and assembly revision

For every absent value, the manual uses **Not specified in the provided documentation**.

## 6. Pro-Variant Exclusion

The planned Pro README identifies IP5306, four-bit SD, audio codec, stereo microphones, speaker/headphone additions, IMU, and a larger TFT as planned Pro features. None are assigned to the base board in the manual. The Pro README is used only as a contradiction detector, especially for the charger claim.
