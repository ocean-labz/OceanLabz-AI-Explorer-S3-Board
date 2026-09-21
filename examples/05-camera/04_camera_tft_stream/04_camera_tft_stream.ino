/**
 * @file    04_camera_tft_stream.ino
 * @author  OceanLabz
 * @date    2026
 * @brief   Camera -> TFT streaming example for the OceanLabz AI Explorer S3 Board.
 *
 *          Streams a live video feed from the camera module straight to the
 *          1.8" SPI TFT display (ST7735, 128x160) -- a standalone electronic
 *          viewfinder that needs no WiFi, no host PC and no JPEG decoding.
 *
 *          How it works:
 *            1. The camera is configured for raw RGB565 output at QVGA
 *               (320x240) with double-buffered frames in PSRAM.
 *            2. Each frame is downsampled with nearest-neighbour scaling
 *               (divide by 2 -> 160x120) into a line buffer.
 *            3. Lines are pushed to the TFT over SPI via the low-level
 *               startWrite() / setAddrWindow() / writePixels() path -- the
 *               fastest blit route in the Adafruit library.
 *
 *          Concepts demonstrated:
 *            - esp_camera raw RGB565 capture (PIXFORMAT_RGB565)
 *            - Nearest-neighbour integer downscaling
 *            - Adafruit_ST7735 raw pixel blitting (setAddrWindow + writePixels)
 *            - RGB565 endianness handling (the camera stores each pixel
 *              HIGH byte first -- already the big-endian byte order the
 *              ST7735 expects -- so pixels are pushed unswapped via
 *              writePixels(bigEndian=true); a serial 'swap' command can
 *              flip the byte order at runtime if a sensor variant differs)
 *            - Frame-rate measurement and an on-screen HUD overlay
 *            - Runtime sensor control (vertical-flip toggle via serial)
 *
 *          Serial commands (115200 baud):
 *            help    -- show command list
 *            info    -- print camera + display configuration
 *            flip    -- toggle vertical flip of the camera sensor
 *            swap    -- toggle RGB565 byte order (fix scrambled colours)
 *            fps     -- toggle the on-screen FPS counter
 *            restart -- soft-reset the board
 *
 *          Camera pin mapping (fixed by board layout -- see
 *          tools/pin_configuration/pins_ai_explorer_s3.h):
 *            XCLK -> GPIO15   PCLK -> GPIO13   VSYNC -> GPIO6   HREF -> GPIO7
 *            SIOD -> GPIO4    SIOC -> GPIO5
 *            D0 -> 11   D1 -> 9    D2 -> 8    D3 -> 10
 *            D4 -> 12   D5 -> 18   D6 -> 17   D7 -> 16
 *
 *          TFT pin mapping (verified working values on this board):
 *            CS -> 45   DC -> 1   RST -> 43   MOSI -> 42   SCLK -> 38   BL -> 44
 *
 * @note  PSRAM MUST be enabled in the Arduino IDE:
 *        Tools -> PSRAM -> "OPI PSRAM"
 */

 // ============================================================
 // Camera Model Selection
 // ============================================================
 // Uncomment exactly ONE of the following lines:
// #define CAMERA_MODEL_OV2640
#define CAMERA_MODEL_OV3660
// #define CAMERA_MODEL_OV5640

// ============================================================
// Includes
// ============================================================
#include <esp_camera.h>
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7735.h>

// ============================================================
// Camera Pin Definitions -- OceanLabz AI Explorer S3
// (Matches CAMERA_MODEL_ESP32S3_EYE pinout in ESP32 camera driver)
// ============================================================
#define PWDN_GPIO_NUM    -1
#define RESET_GPIO_NUM   -1
#define XCLK_GPIO_NUM    15
#define SIOD_GPIO_NUM     4
#define SIOC_GPIO_NUM     5

#define Y2_GPIO_NUM      11
#define Y3_GPIO_NUM       9
#define Y4_GPIO_NUM       8
#define Y5_GPIO_NUM      10
#define Y6_GPIO_NUM      12
#define Y7_GPIO_NUM      18
#define Y8_GPIO_NUM      17
#define Y9_GPIO_NUM      16

#define VSYNC_GPIO_NUM    6
#define HREF_GPIO_NUM     7
#define PCLK_GPIO_NUM    13

// ============================================================
// TFT Pin Definitions -- OceanLabz AI Explorer S3
// (Verified working values on this board. The official board-pinout
//  set from 02_tft_graphics is kept commented out below as a
//  fallback for displays wired to the silkscreen labels.)
// ============================================================
// #define TFT_CS     45
// #define TFT_DC     38
// #define TFT_RST     1            // GPIO1 / U0TXD -- works with Adafruit_ST7735
// #define TFT_MOSI   43
// #define TFT_SCLK   44
// #define TFT_MISO   -1            // not connected on this display
// #define TFT_BL     42

#define TFT_CS     45
#define TFT_DC     1
#define TFT_RST    43
#define TFT_MOSI   42
#define TFT_SCLK   38
#define TFT_MISO   -1            // not connected on this display
#define TFT_BL     44

// ============================================================
// Configuration
// ============================================================
#define FRAME_SIZE      FRAMESIZE_QVGA   // 320x240 -> /2 -> 160x120 on screen
#define XCLK_FREQ_HZ    20000000

// ============================================================
// SPI Bus & Display Object
// ============================================================

// Dedicated FSPI (SPI2) bus -- the standard ESP32-S3 SPI peripheral.
SPIClass tftSPI(FSPI);

// Display object with explicit RST so initR() can toggle it.
Adafruit_ST7735 tft = Adafruit_ST7735(&tftSPI, TFT_CS, TFT_DC, TFT_RST);

// Line buffer for one output row.
// Sized for the widest possible output (largest ST7735 dimension + headroom).
static uint16_t lineBuf[320];

// ============================================================
// State
// ============================================================
static bool         g_cameraOk = false;
static bool         g_showFps = true;
static bool         g_vflip = true;     // proven sensor default
static bool         g_swapBytes = false; // RGB565 software byte-swap ('swap' cmd)
static framesize_t  g_frameSize = FRAME_SIZE;

// FPS accounting
static uint32_t g_frameCount = 0;
static uint32_t g_fps = 0;
static uint32_t g_lastFpsMs = 0;

// ============================================================
// Helper -- Camera ID String
// ============================================================
static const char* cameraIdStr() {
#if defined(CAMERA_MODEL_OV2640)
    return "OV2640";
#elif defined(CAMERA_MODEL_OV3660)
    return "OV3660";
#elif defined(CAMERA_MODEL_OV5640)
    return "OV5640";
#else
    return "UNKNOWN";
#endif
}

// ============================================================
// Helper -- Frame Size String
// ============================================================
static const char* frameSizeStr(framesize_t fs) {
    switch (fs) {
    case FRAMESIZE_QQVGA: return "QQVGA (160x120)";
    case FRAMESIZE_QVGA:  return "QVGA (320x240)";
    case FRAMESIZE_VGA:   return "VGA (640x480)";
    default:              return "other";
    }
}

// ============================================================
// Helper -- Initialise Camera
// (Follows the proven pattern from 01_camera_test)
// ============================================================
static bool initCamera() {
    camera_config_t config;
    config.ledc_channel = LEDC_CHANNEL_0;
    config.ledc_timer = LEDC_TIMER_0;
    config.pin_d0 = Y2_GPIO_NUM;
    config.pin_d1 = Y3_GPIO_NUM;
    config.pin_d2 = Y4_GPIO_NUM;
    config.pin_d3 = Y5_GPIO_NUM;
    config.pin_d4 = Y6_GPIO_NUM;
    config.pin_d5 = Y7_GPIO_NUM;
    config.pin_d6 = Y8_GPIO_NUM;
    config.pin_d7 = Y9_GPIO_NUM;
    config.pin_xclk = XCLK_GPIO_NUM;
    config.pin_pclk = PCLK_GPIO_NUM;
    config.pin_vsync = VSYNC_GPIO_NUM;
    config.pin_href = HREF_GPIO_NUM;
    config.pin_sccb_sda = SIOD_GPIO_NUM;
    config.pin_sccb_scl = SIOC_GPIO_NUM;
    config.pin_pwdn = PWDN_GPIO_NUM;
    config.pin_reset = RESET_GPIO_NUM;
    config.xclk_freq_hz = XCLK_FREQ_HZ;
    config.frame_size = FRAME_SIZE;
    config.pixel_format = PIXFORMAT_RGB565;   // raw pixels -- no JPEG decode
    config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
    config.fb_location = CAMERA_FB_IN_PSRAM;
    config.jpeg_quality = 12;                 // unused for RGB565, must be set
    config.fb_count = 1;

    if (psramFound()) {
        // Double buffer + always return the newest frame -> smooth streaming
        config.fb_count = 2;
        config.grab_mode = CAMERA_GRAB_LATEST;
    }
    else {
        // No PSRAM -- QVGA RGB565 (150 KB) does not fit in DRAM.
        // Fall back to QQVGA (160x120 = 37.5 KB), which maps 1:1 on screen.
        Serial.println(F("WARNING: PSRAM not found -- using QQVGA in DRAM"));
        Serial.println(F("         Enable Tools -> PSRAM -> OPI PSRAM for QVGA."));
        config.frame_size = FRAMESIZE_QQVGA;
        config.fb_location = CAMERA_FB_IN_DRAM;
    }
    g_frameSize = config.frame_size;

    esp_err_t err = esp_camera_init(&config);
    if (err != ESP_OK) {
        Serial.printf("Camera init failed with error 0x%x\n", err);
        return false;
    }

    // Sensor post-init adjustments (from working webserver code)
    sensor_t* s = esp_camera_sensor_get();
    if (s) {
        s->set_vflip(s, g_vflip ? 1 : 0);   // flip vertically
        s->set_brightness(s, 1);            // slight brightness boost
        s->set_saturation(s, 0);            // lower saturation
    }

    g_cameraOk = true;
    return true;
}

// ============================================================
// Helper -- Initialise TFT Display
// (Proven power-up sequence from 02_tft_graphics)
// ============================================================
static void initDisplay() {
    // Power the display (backlight on) BEFORE controller init
    pinMode(TFT_BL, OUTPUT);
    digitalWrite(TFT_BL, HIGH);
    delay(100);                 // settling time for display controller

    // SPI bus: SCK, MISO, MOSI, SS (CS)
    tftSPI.begin(TFT_SCLK, TFT_MISO, TFT_MOSI, TFT_CS);

    // INITR_BLACKTAB is the correct init sequence for this board's
    // 1.8" blue-colour display.
    tft.initR(INITR_BLACKTAB);

    // Landscape: 160 wide x 128 high (USB port on the left)
    tft.setRotation(1);
    tft.fillScreen(ST77XX_BLACK);

    // --- Splash screen ---
    tft.setTextSize(1);
    tft.setTextColor(ST77XX_CYAN);
    tft.setCursor(41, 52);
    tft.print(F("Camera -> TFT"));
    tft.setTextColor(ST77XX_WHITE);
    tft.setCursor(47, 64);
    tft.print(F("starting..."));

    Serial.print(F("TFT ready: "));
    Serial.print(tft.width());
    Serial.print(F("x"));
    Serial.println(tft.height());
}

// ============================================================
// Helper -- Blit one camera frame to the TFT
//
// Downscales the frame with nearest-neighbour sampling so it fits
// the screen width, centres it, and pushes it row by row using
// the raw setAddrWindow()/writePixels() blit path.
// ============================================================
static void blitFrame(camera_fb_t* fb) {
    const int16_t screenW = tft.width();
    const int16_t screenH = tft.height();

    // Integer downscale factor (ceiling division) so the frame fits the width.
    // QVGA 320 -> 160 gives 2; QQVGA 160 -> 160 gives 1.
    int scale = (fb->width + screenW - 1) / screenW;
    if (scale < 1) scale = 1;

    const int outW = fb->width / scale;     // e.g. 320 / 2 = 160
    const int outH = fb->height / scale;     // e.g. 240 / 2 = 120

    // Centre the scaled image on the screen
    const int x0 = (screenW - outW) / 2;     // e.g. 0
    const int y0 = (screenH - outH) / 2;     // e.g. (128-120)/2 = 4

    const uint16_t* src = (const uint16_t*)fb->buf;

    tft.startWrite();
    tft.setAddrWindow(x0, y0, outW, outH);
    for (int y = 0; y < outH; y++) {
        // Point at the source row (every 'scale'-th camera row)
        const uint16_t* row = src + (uint32_t)(y * scale) * fb->width;
        // Sample every 'scale'-th pixel across the row
        for (int x = 0; x < outW; x++) {
            uint16_t p = row[x * scale];
            // Optional software byte-swap (serial 'swap' command) for sensor
            // variants whose RGB565 output is little-endian. Off by default.
            lineBuf[x] = g_swapBytes ? (uint16_t)((p >> 8) | (p << 8)) : p;
        }
        // The camera's RGB565 framebuffer stores each pixel HIGH byte first
        // -- already the big-endian byte order the ST7735 expects on the
        // wire. writePixels() with bigEndian=true (4th arg) pushes the bytes
        // unswapped (writeBytes path). The default bigEndian=false path makes
        // the ESP32 SPI driver byte-swap every pixel (MSB_PIX_SET), which
        // scrambles the colours into a "terminal graphics" look.
        tft.writePixels(lineBuf, outW, true, true);
    }
    tft.endWrite();
}

// ============================================================
// Helper -- Draw the on-screen HUD (FPS counter)
// Redrawn every frame so it stays visible on top of the video.
// ============================================================
static void drawHud() {
    if (!g_showFps) return;
    tft.setTextSize(1);
    tft.setTextColor(ST77XX_GREEN, ST77XX_BLACK);   // bg colour erases old text
    tft.setCursor(2, 1);
    tft.print(g_fps);
    tft.print(F(" fps"));
}

// ============================================================
// Helper -- Show Help
// ============================================================
static void showHelp() {
    Serial.println(F("Commands:"));
    Serial.println(F("  help    -- show this help"));
    Serial.println(F("  info    -- print configuration"));
    Serial.println(F("  flip    -- toggle camera vertical flip"));
    Serial.println(F("  swap    -- toggle RGB565 byte order (fix scrambled colours)"));
    Serial.println(F("  fps     -- toggle on-screen FPS counter"));
    Serial.println(F("  restart -- soft-reset the board"));
    Serial.println();
}

// ============================================================
// Helper -- Print Configuration
// ============================================================
static void printInfo() {
    Serial.println(F("  +-- Configuration -------------------------"));
    Serial.print(F("  | Camera model : "));
    Serial.println(cameraIdStr());
    Serial.print(F("  | Frame size   : "));
    Serial.println(frameSizeStr(g_frameSize));
    Serial.println(F("  | Pixel format : RGB565 (raw)"));
    Serial.print(F("  | PSRAM        : "));
    Serial.println(psramFound() ? F("yes") : F("no"));
    Serial.print(F("  | TFT          : ST7735 "));
    Serial.print(tft.width());
    Serial.print(F("x"));
    Serial.println(tft.height());
    Serial.print(F("  | FPS overlay  : "));
    Serial.println(g_showFps ? F("on") : F("off"));
    Serial.print(F("  | VFlip        : "));
    Serial.println(g_vflip ? F("on") : F("off"));
    Serial.print(F("  | Byte swap    : "));
    Serial.println(g_swapBytes ? F("on") : F("off"));
    Serial.println(F("  +-------------------------------------------"));
    Serial.println();
}

// ============================================================
// Helper -- Process Serial Command
// ============================================================
static void processCommand(const String& cmd) {
    String c = cmd;
    c.trim();
    if (c.length() == 0) return;
    c.toLowerCase();

    if (c == "help") {
        showHelp();
    }
    else if (c == "info") {
        printInfo();
    }
    else if (c == "flip") {
        g_vflip = !g_vflip;
        sensor_t* s = esp_camera_sensor_get();
        if (s) s->set_vflip(s, g_vflip ? 1 : 0);
        Serial.print(F("Vertical flip: "));
        Serial.println(g_vflip ? F("ON") : F("OFF"));
    }
    else if (c == "swap") {
        g_swapBytes = !g_swapBytes;
        Serial.print(F("RGB565 byte swap: "));
        Serial.println(g_swapBytes ? F("ON") : F("OFF"));
    }
    else if (c == "fps") {
        g_showFps = !g_showFps;
        Serial.print(F("FPS overlay: "));
        Serial.println(g_showFps ? F("ON") : F("OFF"));
    }
    else if (c == "restart") {
        Serial.println(F("Restarting..."));
        delay(500);
        ESP.restart();
    }
    else {
        Serial.print(F("Unknown command: \""));
        Serial.print(c);
        Serial.println(F("\". Type 'help'."));
    }
}

// ============================================================
// setup() -- runs once on power-up / reset
// ============================================================
void setup() {
    Serial.begin(115200);
    delay(800);

    Serial.println();
    Serial.println(F("========================================"));
    Serial.println(F(" OceanLabz AI Explorer S3"));
    Serial.println(F(" Camera -> TFT Streaming"));
    Serial.println(F("========================================"));

    // --- TFT first, so status can be shown on screen ---
    initDisplay();

    // --- Camera ---
    Serial.print(F("Initialising camera ("));
    Serial.print(cameraIdStr());
    Serial.println(F(")..."));

    if (!initCamera()) {
        Serial.println(F("Camera init failed -- check PSRAM setting,"));
        Serial.println(F("ribbon cable orientation, and camera model #define."));

        // Show the error on the TFT too
        tft.fillScreen(ST77XX_BLACK);
        tft.setTextSize(1);
        tft.setTextColor(ST77XX_RED, ST77XX_BLACK);
        tft.setCursor(26, 52);
        tft.print(F("CAMERA INIT FAILED"));
        tft.setTextColor(ST77XX_WHITE, ST77XX_BLACK);
        tft.setCursor(20, 66);
        tft.print(F("Check serial monitor"));

        while (true) { delay(1000); }   // halt -- press RESET to retry
    }

    Serial.print(F("Camera ready ("));
    Serial.print(frameSizeStr(g_frameSize));
    Serial.println(F(", RGB565) -- streaming to TFT."));
    Serial.println();
    showHelp();
}

// ============================================================
// loop() -- runs forever
// ============================================================
void loop() {
    static String input;

    // --- Capture and display one frame ---
    if (g_cameraOk) {
        camera_fb_t* fb = esp_camera_fb_get();
        if (fb) {
            if (fb->format == PIXFORMAT_RGB565) {
                blitFrame(fb);
                drawHud();
                g_frameCount++;
            }
            else {
                Serial.println(F("Unexpected pixel format -- skipping frame"));
            }
            esp_camera_fb_return(fb);
        }
        else {
            Serial.println(F("Frame capture failed"));
            delay(100);
        }
    }

    // --- FPS accounting (once per second) ---
    uint32_t now = millis();
    if (now - g_lastFpsMs >= 1000) {
        g_fps = g_frameCount;
        g_frameCount = 0;
        g_lastFpsMs = now;
        Serial.printf("FPS: %lu\n", (unsigned long)g_fps);
    }

    // --- Serial commands ---
    while (Serial.available()) {
        char ch = Serial.read();
        if (ch == '\r' || ch == '\n') {
            if (input.length() > 0) {
                processCommand(input);
                input = "";
            }
        }
        else {
            input += ch;
        }
    }
}
