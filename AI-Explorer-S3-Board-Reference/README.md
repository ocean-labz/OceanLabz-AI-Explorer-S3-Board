# OceanLabz AI Explorer S3 Board Reference Package

## Package Scope

This standalone package consolidates the technical information present in the source repository for the **OceanLabz AI Explorer S3 Board (base model)**. It does not describe the planned AI Explorer S3 Pro as if those features were present on the base board.

The package was prepared by cross-checking repository documentation against pin headers, configuration files, and implemented examples. Conflicting claims are retained and identified. No schematic, PCB design file, component datasheet, production drawing, or verified board photograph was available in the source repository.

## Board Identification

| Item | Repository evidence |
|---|---|
| Product name | OceanLabz AI Explorer S3 Board |
| Model covered | Base model, not Pro |
| PCB revision | Custom PCB v1.0 (repository claim) |
| Module | ESP32-S3-WROOM-1-N16R8 (repository claim) |
| Package revision | 1.0.0-draft |
| Source state | Unreleased repository documentation; release v0.1.0 is marked TBD |
| Audit date | 2026-08-07 |

## Package Contents

| File | Purpose |
|---|---|
| `README.md` | Package overview, navigation, and source policy |
| `BOARD_REFERENCE_MANUAL.md` | Consolidated board reference manual and datasheet-style guide |
| `SOURCE_TRACEABILITY.md` | Evidence hierarchy, source coverage, conflicts, and unsupported references |
| `HARDWARE_VERIFICATION_CHECKLIST.md` | Physical checks required to resolve repository uncertainty |

## Feature Summary

Repository sources describe an ESP32-S3 board with 16 MB flash, 8 MB OPI PSRAM, native USB, 2.4 GHz Wi-Fi, Bluetooth Low Energy, an onboard INMP441 I2S microphone, MAX98357A I2S speaker amplifier, microSD slot, camera connector, RGB LED, and external display interfaces. The implemented examples strongly support the audio, RGB LED, 1-bit SD_MMC, OLED, and one camera pin mapping.

Battery charging, TFT signal ordering, camera pin ordering, some component-level electrical values, and several connector details are not sufficiently established. See `SOURCE_TRACEABILITY.md` before designing external hardware around those claims.

## Document Structure

The reference manual covers:

1. Product overview and feature summary
2. Technical specifications and ESP32-S3 module
3. Pin assignments and shared-resource restrictions
4. Power, USB, and disputed battery information
5. OLED and TFT display interfaces
6. Camera, audio, and SD storage interfaces
7. buttons, reset, RGB LED, and communications
8. Memory, software setup, programming, and examples
9. Limitations, troubleshooting, and revision information

## Source and Confidence Policy

The package uses four evidence labels:

| Label | Meaning |
|---|---|
| **Implemented** | Repeated consistently in executable source code or configuration |
| **Documented** | Stated in repository prose but not independently demonstrated |
| **Conflicting** | Repository sources provide incompatible values or descriptions |
| **Unspecified** | The repository does not provide the information |

Where information is absent, the manual uses the required statement: **Not specified in the provided documentation**.

Repository code is treated as stronger implementation evidence than index prose, but code cannot prove PCB routing. Every disputed physical connection remains subject to board-level verification.

## Primary References

The most useful source files were the root board overview, the central pin-definition header, the base variant description, peripheral guides, implemented examples, Arduino setup instructions, and troubleshooting guide. The planned Pro variant was consulted only to detect contradictions and prevent Pro-only features from being assigned to the base board.

## Missing or Unverified Information

The source repository does not contain actual component datasheets, schematics, PCB files, connector drawings, pin-1 illustrations, production test results, compliance certificates, or populated asset diagrams. Important unverified areas include:

- Battery connector type, polarity, charger presence, charger IC, and charge current
- Power-tree topology, regulator part number, rail tolerances, and current limits by connector
- Definitive TFT MOSI/SCLK PCB routing
- Definitive camera connector pin order and GPIO routing
- Camera connector mating part and supported ribbon specification
- GPIO header layout, connector names, and complete exposed-pin map
- Absolute maximum ratings, ESD ratings, operating temperature, and certifications
- Exact board mass, mounting-hole positions, and full mechanical drawing
- TFT and OLED connectors, if any, versus external wiring only
- Presence and behavior of controls other than BOOT and RESET

## Original Repository Integrity

This package is intentionally separate. Creation of these documents does not require modification, deletion, renaming, or replacement of any original project file.
