# 04 — Camera → TFT Streaming

## Description

Stream a **live video feed** from the camera module straight to the **1.8" SPI TFT display** (ST7735, 128×160) — a standalone electronic viewfinder that needs **no WiFi, no host PC, and no JPEG decoding**.

The camera is configured for **raw RGB565 output** at QVGA (320×240). Each frame is downsampled 2:1 with nearest-neighbour scaling to 160×120 and pushed to the TFT over SPI using the low-level `setAddrWindow()` + `writePixels()` blit path — the fastest route in the Adafruit library. An on-screen FPS counter and serial commands round out the demo.

| Feature | Detail |
|---------|--------|
| Camera output | RGB565 raw (no JPEG decode overhead) |
| Frame size | QVGA 320×240 → scaled to 160×120 |
| Display area | 160×120 centred on 160×128 landscape screen |
| Blit method | `startWrite()` / `setAddrWindow()` / `writePixels()` |
| Endianness | Camera's high-byte-first RGB565 pushed unswapped (`bigEndian=true`); runtime `swap` command as fallback |
| HUD | Live FPS counter (toggle via serial) |
| Serial control | `help`, `info`, `flip`, `swap`, `fps`, `restart` |

## Required Hardware

- OceanLabz AI Explorer S3 Board
- OV2640 camera module (or OV3660/OV5640)
- **1.8" SPI TFT display (ST7735, 128×160)** — blue-tab variant
- Female-to-female jumper wires (8)

## Required Libraries

| Library | Version | Author | Install via Library Manager |
|---------|:-------:|--------|----------------------------|
| **Adafruit ST7735** | ≥ 1.10.0 | Adafruit | `Adafruit ST7735` |
| **Adafruit GFX** | ≥ 1.11.0 | Adafruit | `Adafruit GFX` |
| ESP32 Camera | — | Espressif | Built-in (ESP32 Arduino Core) |

> ⚠️ **Do not use TFT_eSPI** — it suffers from a `StoreProhibited` crash on this board. Use **Adafruit_ST7735** as this sketch does.

## Wiring

Connect the camera via the FPC ribbon cable (**metal contacts facing the board**). Wire the TFT as follows:

| TFT Pin | AI Explorer S3 GPIO |
|---------|:-------------------:|
| BL (Backlight) | **44** |
| MOSI | **42** |
| CLK | **38** |
| DC | **1** |
| RST | **43** |
| CS | **45** |
| VCC | **3.3V** |
| GND | **GND** |

> ⚠️ **Pin note:** The values above are the verified working set used by this sketch. An alternative pin set matching the board's silkscreen labels (BL = 42, MOSI = 43, CLK = 44, DC = 38, RST = 1, CS = 45) is kept in a commented-out block in the sketch — swap the blocks if your display is wired that way.

> ⚠️ **Shared pins:** Several of these GPIOs are shared with other peripherals (I²C OLED, UART). Do **not** connect conflicting devices at the same time.

## Steps

1. Install **Adafruit ST7735** (and its dependency **Adafruit GFX**) via Library Manager
2. Connect the camera and TFT display as per the wiring table
3. Open [`04_camera_tft_stream.ino`](04_camera_tft_stream.ino)
4. Select **Board**: `ESP32S3 Dev Module`
5. Select **Tools → PSRAM → OPI PSRAM** (required)
6. Select your COM port and click **Upload**
7. The TFT shows a splash, then the live camera feed starts

## Expected Output

**Serial Monitor (115200 baud):**
```
========================================
 OceanLabz AI Explorer S3
 Camera -> TFT Streaming
========================================
TFT ready: 160x128
Initialising camera (OV2640)...
Camera ready (QVGA (320x240), RGB565) -- streaming to TFT.

Commands:
  help    -- show this help
  info    -- print configuration
  flip    -- toggle camera vertical flip
  swap    -- toggle RGB565 byte order (fix scrambled colours)
  fps     -- toggle on-screen FPS counter
  restart -- soft-reset the board

FPS: 18
FPS: 19
```

**On the TFT:** a live 160×120 video feed centred on the screen, with a green FPS counter in the top-left corner.

## Serial Commands

| Command | Action |
|---------|--------|
| `help` | Show the command list |
| `info` | Print camera + display configuration |
| `flip` | Toggle camera vertical flip (if the image is upside-down) |
| `swap` | Toggle RGB565 byte order — fixes scrambled / "terminal-graphics" colours |
| `fps` | Toggle the on-screen FPS counter |
| `restart` | Soft-reset the board |

## How It Works

```
Camera (OV2640)                AI Explorer S3                     TFT (ST7735)
┌─────────────┐   parallel   ┌──────────────────┐    SPI 40 MHz   ┌────────────┐
│ QVGA RGB565 │ ───────────▶ │ nearest-neighbour │ ──────────────▶ │ 160×120    │
│ 320×240     │   DVP bus    │ downscale 2:1     │  setAddrWindow │ centred on │
│ @ 20 MHz    │              │ into line buffer  │  + writePixels │ 160×128    │
└─────────────┘              └──────────────────┘                 └────────────┘
```

1. **Capture** — `esp_camera_fb_get()` returns a raw RGB565 frame from PSRAM (double-buffered, `CAMERA_GRAB_LATEST` so stale frames are skipped)
2. **Downscale** — every 2nd pixel across every 2nd row is copied into a 160-pixel line buffer (nearest-neighbour)
3. **Blit** — one `setAddrWindow()` for the whole frame, then each row is pushed with `writePixels(..., bigEndian=true)`. The camera's RGB565 framebuffer already stores each pixel **high byte first** — exactly the big-endian byte order the ST7735 expects — so the bytes are sent unswapped. (The default `bigEndian=false` path makes the ESP32 SPI driver byte-swap every pixel, which scrambles the colours into a "terminal-graphics" look.)

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Camera init fails | Enable **Tools → PSRAM → OPI PSRAM**; check ribbon cable orientation (contacts facing board) |
| Camera init fails | Verify the camera model `#define` matches your module |
| White screen | This board requires **Adafruit_ST7735**, not TFT_eSPI |
| Backlight but no image | Try other init variants: `INITR_GREENTAB`, `INITR_144GREENTAB`, `INITR_MINI160x80` |
| Scrambled colours / "terminal-graphics" look | Type `swap` in the Serial Monitor to flip the RGB565 byte order |
| Wrong colour tint | Change the `initR()` parameter to a different tab variant |
| Image upside-down | Type `flip` in the Serial Monitor |
| Low FPS | Ensure PSRAM is enabled (DRAM fallback uses QQVGA); use a 3A power supply |
| Display flickers | Power supply insufficient — use battery or 3A supply |
| "PSRAM not found" warning | Set **Tools → PSRAM → OPI PSRAM** — sketch falls back to QQVGA in DRAM |

## Related Examples

- [Camera Test](../01_camera_test/) — capture a single frame, print info to Serial
- [Camera Streaming](../02_camera_streaming/) — stream over WiFi to a browser
- [Camera + SD Capture](../03_camera_sd_capture/) — save photos to SD card
- [TFT Graphics](../../02-display/02_tft_graphics/) — display primitives reference
