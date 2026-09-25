# Hardware Verification Checklist

**Purpose:** Resolve physical and electrical uncertainties before the reference package is used as a production datasheet or external-hardware design authority.

## 1. Board Identity and Documentation

- [ ] Photograph both board sides, including silkscreen, module marking, connector labels, and revision marking.
- [ ] Record the exact ESP32-S3 module order code and compare it with `ESP32-S3-WROOM-1-N16R8`.
- [ ] Record the board revision and manufacturing date/code.
- [ ] Obtain the authoritative schematic, PCB layout, BOM, and assembly drawing.
- [ ] Confirm whether the shipped board is the base Custom PCB v1.0 and not the planned Pro variant.

## 2. Power and Battery

- [ ] Trace USB-C VBUS, VIN, regulator input, and 3.3 V rail in the schematic.
- [ ] Identify the 3.3 V regulator part number, package, input range, dropout, thermal rating, and current rating.
- [ ] Measure 3.3 V rail voltage at idle and under representative camera, SD, audio, Wi-Fi, and USB loads.
- [ ] Determine whether the claimed 3 A rail is an input rating, regulator rating, or another rail claim.
- [ ] Identify input protection, reverse-polarity protection, fuse/PTC, ESD parts, and power-path behavior.
- [ ] Locate any battery connector and record connector type, pin order, polarity, and silkscreen.
- [ ] Confirm whether a charger IC is populated on the base board.
- [ ] If present, identify charger IC, supported chemistry/cell count, charge current, termination, thermal regulation, and battery protection.
- [ ] Test simultaneous USB, VIN, and battery operation only with a controlled current-limited setup.
- [ ] Record safe input-voltage limits and prohibited connections.

## 3. USB and Boot

- [ ] Identify whether USB-C connects directly to native USB, USB Serial/JTAG, a USB-UART bridge, or multiple paths.
- [ ] Confirm USB data-line routing and ESD protection.
- [ ] Verify BOOT button electrical polarity and GPIO0 connection.
- [ ] Verify RESET button/reset circuit and whether auto-reset is supported.
- [ ] Test normal upload, manual download mode, native USB CDC, and USB Serial/JTAG enumeration.
- [ ] Record the correct driver requirements, if any.

## 4. Camera Connector and GPIO Routing

- [ ] Identify the FPC connector manufacturer, part number, pitch, pin count, and contact orientation.
- [ ] Produce a pin-1 annotated connector drawing.
- [ ] Perform continuity tests from FPC contacts to ESP32-S3 GPIOs.
- [ ] Resolve the two repository camera maps and publish one authoritative table.
- [ ] Verify camera power rails, decoupling, reset, power-down, XCLK level, and SCCB pull-ups.
- [ ] Test OV2640, OV3660, and OV5640 separately if they are claimed as supported.
- [ ] Verify maximum reliable frame size and frame-buffer behavior with and without PSRAM.

## 5. TFT and OLED Interfaces

- [ ] Identify whether display connections are dedicated connectors or expected jumper wiring.
- [ ] Trace GPIO42 and GPIO38 to the intended TFT signals and verify the MOSI/CLK mapping.
- [ ] Verify TFT CS45, DC1, RST43, and backlight44.
- [ ] Identify supported TFT controller(s), panel dimensions, tab/init variant, voltage, and logic-level requirements.
- [ ] Confirm whether MISO is physically absent or merely unused by the example.
- [ ] Verify OLED SDA38/SCL42, pull-ups, 3.3 V compatibility, and address options.
- [ ] Test whether OLED and TFT can ever coexist safely; document the required multiplexing if so.

## 6. Audio

- [ ] Identify the exact INMP441 and MAX98357A component markings.
- [ ] Verify microphone GPIO39/40/41 routing, I2S port assumptions, left/right channel strap, and clock polarity.
- [ ] Verify amplifier GPIO21/48/47 routing and I2S format.
- [ ] Identify amplifier supply rail, gain configuration, shutdown/mode pins, filtering, and thermal design.
- [ ] Confirm SPK+/SPK- connector polarity and bridged-output behavior.
- [ ] Measure continuous output power into supported loads without exceeding thermal or rail limits.
- [ ] Document microphone acoustic response and speaker output only from measured data or component datasheets.
- [ ] Test simultaneous microphone capture and speaker playback with both legacy and new I2S examples.

## 7. SD_MMC

- [ ] Identify the microSD connector, card-detect switch, and write-protect behavior.
- [ ] Confirm CMD3, CLK2, and D0=46 continuity.
- [ ] Confirm D1-D3 are unconnected or document their actual routing.
- [ ] Verify required pull-ups and signal-voltage level compatibility.
- [ ] Benchmark read/write behavior across representative cards.
- [ ] Resolve FAT32 versus exFAT support with tested cards and the actual filesystem stack.
- [ ] Record maximum tested card capacity and safe sustained write rate.

## 8. RGB LED and Other Controls

- [ ] Confirm GPIO14 LED data routing and LED supply voltage.
- [ ] Verify WS2812B color order and signal integrity at boot and during camera operation.
- [ ] Resolve the conflicting claim that GPIO14 is camera VSYNC.
- [ ] Inventory all buttons, touch pads, jumpers, test points, headers, and status indicators.
- [ ] Record GPIO numbers, active levels, pull resistors, and boot-time restrictions for every control.

## 9. Mechanical and Environmental Data

- [ ] Measure board length, width, thickness, and mass.
- [ ] Measure mounting-hole positions, hole diameter, edge clearances, and keep-outs.
- [ ] Record connector envelope and cable bend/retention requirements.
- [ ] Determine operating and storage temperature ranges from component limits and validation.
- [ ] Record humidity, vibration, ESD, and compliance ratings if applicable.

## 10. Release Gate

Do not label the package a final production datasheet until:

- [ ] All conflicting GPIO maps are resolved by schematic and continuity evidence.
- [ ] Battery/charger status is confirmed.
- [ ] Power ratings and input limits are measured or supported by authoritative component data.
- [ ] Camera and display connector drawings are published.
- [ ] Mechanical and environmental specifications are supplied.
- [ ] The manual's source traceability table is updated with verification records and dates.
- [ ] A released hardware revision and document revision are assigned.
