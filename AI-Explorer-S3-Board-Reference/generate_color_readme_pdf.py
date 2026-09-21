from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, PageBreak, PageTemplate, Paragraph, Spacer,
    Table, TableStyle
)

OUT = Path(__file__).with_name("OceanLabz_AI_Explorer_S3_README.pdf")
BOARD_IMAGE = Path(__file__).with_name("AI-Explorer-S3-Board-image.png")
BOARD_BACK_IMAGE = Path(__file__).with_name("AI-Explorer-S3-Board-Back.png")
W, H = A4
NAVY = HexColor("#102A43")
BLUE = HexColor("#1261A0")
CYAN = HexColor("#00A6C7")
TEAL = HexColor("#00A896")
GREEN = HexColor("#2DA44E")
ORANGE = HexColor("#F47C48")
RED = HexColor("#D64545")
PURPLE = HexColor("#725AC1")
INK = HexColor("#243B53")
MUTED = HexColor("#627D98")
LIGHT = HexColor("#F3F8FC")
WHITE = colors.white
CW = W - 32 * mm

base = getSampleStyleSheet()
styles = {
    "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=21, leading=25, textColor=NAVY, spaceAfter=8),
    "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=BLUE, spaceBefore=6, spaceAfter=5),
    "body": ParagraphStyle("body", parent=base["BodyText"], fontName="Helvetica", fontSize=9.2, leading=13.5, textColor=INK, spaceAfter=6),
    "small": ParagraphStyle("small", parent=base["BodyText"], fontName="Helvetica", fontSize=8, leading=11, textColor=MUTED),
    "head": ParagraphStyle("head", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.2, leading=10, textColor=WHITE),
    "cell": ParagraphStyle("cell", parent=base["Normal"], fontName="Helvetica", fontSize=8.1, leading=10.3, textColor=INK),
    "card": ParagraphStyle("card", parent=base["BodyText"], fontName="Helvetica", fontSize=8.5, leading=12, textColor=INK),
}


def p(text, style="body"):
    return Paragraph(text, styles[style])


def section(number, title, color):
    t = Table([[p(str(number), "head"), p(title, "h1")]], colWidths=[12 * mm, CW - 12 * mm], rowHeights=[14 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), color), ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("LINEBELOW", (1, 0), (1, 0), 1.5, color),
    ]))
    return t


def table(headers, rows, widths, color=BLUE):
    data = [[p(x, "head") for x in headers]] + [[p(str(x), "cell") for x in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), color), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]),
        ("GRID", (0, 0), (-1, -1), .35, HexColor("#C8D8E6")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def callout(title, text, color=ORANGE, bg=HexColor("#FFF7DC")):
    t = Table([[p(f"<b>{title}</b><br/>{text}", "card")]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), .7, color),
        ("LINEBEFORE", (0, 0), (0, -1), 5, color), ("LEFTPADDING", (0, 0), (-1, -1), 11),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def cards(items):
    width = (CW - 7) / 2
    rows = []
    for i in range(0, len(items), 2):
        row = []
        for title, body, color in items[i:i + 2]:
            c = Table([[p(f"<b>{title}</b><br/>{body}", "card")]], colWidths=[width])
            c.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), WHITE), ("BOX", (0, 0), (-1, -1), .6, HexColor("#D5E3EE")),
                ("LINEBEFORE", (0, 0), (0, -1), 5, color), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]))
            row.append(c)
        if len(row) == 1:
            row.append("")
        rows.append(row)
    grid = Table(rows, colWidths=[width, width])
    grid.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return grid


def cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY); canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.setFillColor(BLUE); canvas.circle(W - 5 * mm, H - 8 * mm, 55 * mm, fill=1, stroke=0)
    canvas.setFillColor(CYAN); canvas.circle(5 * mm, 8 * mm, 48 * mm, fill=1, stroke=0)
    canvas.setFillColor(TEAL); canvas.circle(W - 6 * mm, 15 * mm, 25 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE); canvas.roundRect(31 * mm, 205 * mm, W - 62 * mm, 17 * mm, 8 * mm, fill=1, stroke=0)
    canvas.setFillColor(NAVY); canvas.setFont("Helvetica-Bold", 15); canvas.drawCentredString(W / 2, 211 * mm, "OCEANLABZ")
    canvas.setFillColor(WHITE); canvas.setFont("Helvetica-Bold", 30); canvas.drawCentredString(W / 2, 167 * mm, "AI EXPLORER S3")
    canvas.setFont("Helvetica-Bold", 24); canvas.drawCentredString(W / 2, 153 * mm, "BOARD")
    canvas.setFillColor(HexColor("#D9F3FA")); canvas.setFont("Helvetica", 14); canvas.drawCentredString(W / 2, 137 * mm, "Quick Reference and Getting Started Guide")
    labels = [("ESP32-S3", 31 * mm, CYAN), ("AI + Vision", 84 * mm, PURPLE), ("Audio", 137 * mm, ORANGE)]
    for label, x, color in labels:
        canvas.setFillColor(color); canvas.roundRect(x, 112 * mm, 42 * mm, 11 * mm, 5 * mm, fill=1, stroke=0)
        canvas.setFillColor(WHITE); canvas.setFont("Helvetica-Bold", 9); canvas.drawCentredString(x + 21 * mm, 116 * mm, label)
    canvas.setStrokeColor(HexColor("#73D6E5")); canvas.roundRect(30 * mm, 61 * mm, W - 60 * mm, 32 * mm, 5 * mm, fill=0, stroke=1)
    canvas.setFillColor(WHITE); canvas.setFont("Helvetica-Bold", 11); canvas.drawCentredString(W / 2, 81 * mm, "Built for makers, students, and developers")
    canvas.setFillColor(HexColor("#D9F3FA")); canvas.setFont("Helvetica", 9.5); canvas.drawCentredString(W / 2, 71 * mm, "Camera | I2S Audio | Displays | microSD | Wi-Fi | BLE")
    canvas.setFillColor(WHITE); canvas.setFont("Helvetica-Bold", 9); canvas.drawString(16 * mm, 16 * mm, "README Edition")
    canvas.setFont("Helvetica", 8); canvas.drawRightString(W - 16 * mm, 16 * mm, "August 2026")
    canvas.restoreState()


def page(canvas, doc):
    canvas.saveState(); n = canvas.getPageNumber() - 1
    canvas.setFillColor(NAVY); canvas.rect(0, H - 10 * mm, W, 10 * mm, fill=1, stroke=0)
    canvas.setFillColor(CYAN); canvas.rect(0, H - 10 * mm, 42 * mm, 10 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE); canvas.setFont("Helvetica-Bold", 8.5); canvas.drawString(16 * mm, H - 6.3 * mm, "OCEANLABZ")
    canvas.setFont("Helvetica", 8); canvas.drawRightString(W - 16 * mm, H - 6.3 * mm, "AI Explorer S3 Board")
    canvas.setStrokeColor(HexColor("#D5E3EE")); canvas.line(16 * mm, 12 * mm, W - 16 * mm, 12 * mm)
    canvas.setFillColor(MUTED); canvas.setFont("Helvetica", 7.5); canvas.drawString(16 * mm, 7.5 * mm, "Color Quick Reference")
    canvas.drawRightString(W - 16 * mm, 7.5 * mm, str(n)); canvas.restoreState()


def story():
    s = [PageBreak(), section(1, "Board at a Glance", CYAN), Spacer(1, 4)]
    s += [p("The <b>OceanLabz AI Explorer S3 Board</b> is a compact development platform designed to bring sensing, multimedia, connectivity, and edge-AI experimentation together on one board. Its ESP32-S3 module provides dual-core processing, vector instructions, external PSRAM, native USB, Wi-Fi, and Bluetooth Low Energy. Around that core, the board exposes practical interfaces for a parallel camera, digital I2S audio, OLED or TFT displays, microSD storage, status indication, and user controls."), p("The board is intended for students, makers, educators, and embedded developers who want to move from a basic Arduino sketch to camera streaming, audio capture, local storage, and connected AI prototypes without assembling every subsystem from separate modules."), cards([
        ("ESP32-S3", "Dual-core LX7 processing up to 240 MHz, 16 MB flash, and 8 MB OPI PSRAM provide room for larger sketches, frame buffers, and multimedia workloads.", CYAN),
        ("Vision", "The camera interface is represented by examples for OV2640, OV3660, and OV5640 sensors, supporting still capture and browser-based streaming projects.", PURPLE),
        ("Audio", "An INMP441 digital microphone captures I2S audio, while a MAX98357A amplifier interface provides digital speaker output for tones, prompts, and media playback.", ORANGE),
        ("Displays", "The board supports compact I2C OLEDs and SPI TFT displays for text, status screens, graphics, and camera-viewfinder experiments.", BLUE),
        ("Storage", "The microSD interface supports FAT32 file storage for logs, recorded audio, media, and captured camera frames; examples use 1-bit SD_MMC mode.", GREEN),
        ("Connectivity", "Native USB simplifies programming and serial monitoring, while 2.4 GHz Wi-Fi and Bluetooth 5 LE enable connected applications and wireless control.", TEAL),
    ]), Spacer(1, 6)]
    s += [p("Core specifications", "h2"), table(["Item", "Description"], [
        ("Module", "ESP32-S3-WROOM-1-N16R8"), ("Processor", "Dual-core Xtensa LX7, up to 240 MHz"),
        ("Memory", "512 KB SRAM, 16 MB flash, 8 MB OPI PSRAM"), ("Wireless", "Wi-Fi 4 and Bluetooth 5 LE"),
        ("Programming", "Arduino IDE 2.x; fallback board: ESP32S3 Dev Module"), ("USB", "USB Type-C with native USB Serial/JTAG"),
        ("Dimensions", "60 mm x 40 mm - repository claim"),
    ], [45 * mm, CW - 45 * mm], CYAN), Spacer(1, 7), callout("Display sharing", "OLED and TFT use GPIO43 and GPIO44. Use only one display type at a time for the documented examples.")]

    board_photo = Image(str(BOARD_IMAGE), width=166 * mm, height=166 * mm)
    board_photo.hAlign = "CENTER"
    s += [PageBreak(), section(2, "Annotated Hardware Tour", TEAL), Spacer(1, 4),
          p("The annotated board photograph provides a practical orientation guide before connecting power or peripherals. It identifies the central ESP32-S3-WROOM-1 module, installed OV3660 camera, FPC camera connector, USB Type-C input, reset and boot controls, display headers, speaker connector, slide switch, indicator LEDs, RGB LED, and visible power-management components."),
          board_photo, Spacer(1, 5),
          p("<b>Top and center:</b> The wireless module and camera occupy the main processing and vision area. The camera ribbon enters the wide FPC connector below the module. The antenna region at the top of the ESP32-S3 module should remain clear of metal objects and dense wiring for better wireless performance."),
          p("<b>Edges and controls:</b> The OLED header is located along the upper-right edge, the TFT header runs vertically on the right, and the speaker connector is positioned beside the camera connector. RESET restarts the processor; BOOT is used with RESET to enter download mode when normal USB uploading is unavailable."),
          callout("Image interpretation", "The image is useful for locating components, but labels alone do not establish electrical ratings or resolve conflicting repository claims. In particular, battery-charging behavior, connector polarity, and charge current still require confirmed hardware documentation.", RED, HexColor("#FDECEC"))]

    board_back_photo = Image(str(BOARD_BACK_IMAGE), width=166 * mm, height=166 * mm)
    board_back_photo.hAlign = "CENTER"
    s += [PageBreak(), section("2B", "Rear Hardware Tour", PURPLE), Spacer(1, 4),
          p("The rear view exposes several important functional areas that are not visible from the component side. The annotated photograph identifies the onboard INMP441 digital microphone, microSD card slot, and battery connector. It also shows the underside routing area, mounting holes, regulatory markings, QR references, and the printed reminder that the TFT and OLED interfaces share the same pins."),
          board_back_photo, Spacer(1, 5),
          p("<b>Audio input:</b> The INMP441 microphone is positioned within a clearly marked circular area on the upper-left portion of the rear face. Its digital I2S connection allows firmware to capture speech, sound, and test signals without requiring an external analog microphone circuit."),
          p("<b>Storage and battery connection:</b> The microSD socket occupies the lower-left area and provides removable storage for logs, audio files, media, and camera captures. The battery connector is located at the upper-right and is marked BATT+ and GND on the board silkscreen. Confirm battery chemistry, connector mating, polarity, voltage, and charging behavior before attaching a battery."),
          callout("Rear-side handling", "Keep the underside clear of conductive surfaces while powered. Avoid pressing on the microphone opening or microSD socket, and remove power before inserting, removing, or rewiring external hardware.", ORANGE, HexColor("#FFF7DC"))]

    s += [PageBreak(), section(3, "Pin Reference", BLUE), Spacer(1, 4)]
    s += [p("Audio, storage, and LED", "h2"), table(["Peripheral", "Signal", "GPIO"], [
        ("INMP441 microphone", "WS / SCK / SD", "39 / 40 / 41"), ("MAX98357A amplifier", "LRCK / BCLK / DIN", "21 / 48 / 47"),
        ("microSD", "CMD / CLK / D0", "3 / 2 / 46"), ("WS2812B RGB LED", "Data", "14"),
    ], [58 * mm, 65 * mm, CW - 123 * mm], BLUE), Spacer(1, 7)]
    s += [p("Display connections", "h2"), table(["Display", "Signals", "GPIO"], [
        ("I2C OLED", "SDA / SCL", "43 / 44"), ("SPI TFT", "BL / MOSI / SCLK", "42 / 43 / 44"),
        ("SPI TFT", "DC / RST / CS", "38 / 1 / 45"),
    ], [48 * mm, 70 * mm, CW - 118 * mm], PURPLE), Spacer(1, 6), callout("TFT mapping note", "The working ST7735 example uses MOSI=GPIO43 and SCLK=GPIO44. Some README tables reverse these signals. Follow the exact example used for your display.", ORANGE), Spacer(1, 8)]
    s += [p("Camera implementation map", "h2"), table(["Signal", "GPIO", "Signal", "GPIO"], [
        ("XCLK", "15", "VSYNC", "6"), ("SCCB SDA / SCL", "4 / 5", "HREF / PCLK", "7 / 13"),
        ("D0 / D1", "11 / 9", "D2 / D3", "8 / 10"), ("D4 / D5", "12 / 18", "D6 / D7", "17 / 16"),
        ("PWDN / RESET", "Not connected", "XCLK", "20 MHz in examples"),
    ], [44 * mm, 38 * mm, 48 * mm, CW - 130 * mm], TEAL), Spacer(1, 6), callout("Camera caution", "Camera prose and examples contain different maps. This table follows repeated executable examples; physical connector order still requires hardware verification.", RED, HexColor("#FDECEC"))]

    s += [PageBreak(), section(4, "Getting Started", GREEN), Spacer(1, 4),
          p("Arduino IDE provides the simplest supported development path. A correct board profile is important because flash size, PSRAM mode, USB behavior, and partition selection directly affect camera and audio applications. Begin with a basic LED sketch to validate USB communication before adding external peripherals.")]
    steps = [
        ("1. Install Arduino IDE", "Install Arduino IDE 2.x from arduino.cc."),
        ("2. Add ESP32 support", "Install esp32 by Espressif Systems through Boards Manager."),
        ("3. Select the board", "Choose AI Explorer S3 if available, otherwise ESP32S3 Dev Module."),
        ("4. Configure memory", "Use 16 MB flash, enable OPI PSRAM, and enable USB CDC On Boot."),
        ("5. Connect USB", "Use a data-capable USB Type-C cable and select the correct port."),
        ("6. Upload Blink", "Open examples/01-basics/01_blink/01_blink.ino and verify the RGB LED."),
    ]
    s += [cards([(a, b, [GREEN, CYAN, BLUE, PURPLE, ORANGE, TEAL][i]) for i, (a, b) in enumerate(steps)]), Spacer(1, 7)]
    s += [p("Recommended Arduino settings", "h2"), table(["Setting", "Value"], [
        ("Board", "ESP32S3 Dev Module if the custom entry is unavailable"), ("Upload speed", "921600; fallback 115200"),
        ("USB CDC On Boot", "Enabled"), ("Flash size", "16 MB"), ("PSRAM", "OPI PSRAM"),
        ("Partition", "16M Flash (3M APP / 9.9MB FATFS)"), ("Arduino / Events core", "Core 1 / Core 1"),
    ], [55 * mm, CW - 55 * mm], GREEN), Spacer(1, 7), callout("Upload recovery", "Hold BOOT, press RESET, release RESET, then release BOOT. Select the new port and upload again.")]

    s += [PageBreak(), section(5, "Example Projects", ORANGE), Spacer(1, 4),
          p("The repository examples form a progressive learning path. Beginner sketches verify the board and USB connection; intermediate projects introduce one peripheral at a time; advanced projects combine camera, storage, audio, and networking. Reading the matching example README before wiring a peripheral helps ensure that the selected library and pin map match the source code.")]
    s += [table(["Level", "Example", "Purpose"], [
        ("Beginner", "Blink", "Onboard RGB LED"), ("Beginner", "Serial Test", "USB serial output"),
        ("Beginner", "Hello World", "Basic GPIO and serial"), ("Intermediate", "OLED Hello", "I2C display"),
        ("Intermediate", "TFT Graphics", "ST7735 SPI graphics"), ("Intermediate", "Mic Recorder", "INMP441 capture"),
        ("Intermediate", "Speaker Test", "MAX98357A output"), ("Intermediate", "SD Test / Logger", "FAT32 files with 1-bit SD_MMC"),
        ("Advanced", "Camera Test", "Camera initialization and capture"), ("Advanced", "Camera Streaming", "Wi-Fi browser stream"),
        ("Advanced", "Camera + SD", "Save camera images"), ("Advanced", "MP3 Player", "Audio from microSD"),
        ("Advanced", "Voice Assistant", "Audio capture and network service flow"),
    ], [30 * mm, 58 * mm, CW - 88 * mm], ORANGE), Spacer(1, 9), callout("Suggested path", "Blink -> Serial -> OLED or SD -> Audio -> Camera -> Integrated AI projects", TEAL, HexColor("#E6F7F5")), Spacer(1, 7), callout("Example availability", "Some advanced folders contain documentation without a corresponding saved sketch. Start with examples that include an .ino source file.")]

    s += [PageBreak(), section(6, "Troubleshooting", RED), Spacer(1, 4),
          p("Most first-use problems are caused by charge-only USB cables, incorrect Arduino options, shared display pins, incompatible display controllers, improperly seated camera ribbons, or insufficient power. Test one subsystem at a time and return to the Blink example whenever a more complex project behaves unexpectedly.")]
    s += [table(["Problem", "Quick checks"], [
        ("Board not detected", "Use a data USB cable; try another port; press RESET; enter BOOT download mode."),
        ("Upload fails", "Select the correct board and port; update ESP32 core; lower speed to 115200."),
        ("OLED not working", "Check GPIO43/44, address 0x3C or 0x3D, 3.3 V power, and library."),
        ("TFT not working", "Confirm controller/library and the working example's MOSI43/SCLK44 mapping."),
        ("Audio not working", "Match I2S pins, speaker wiring, sample rate, and 3.3 V logic."),
        ("SD card fails", "Use FAT32 and 1-bit mode; check CMD3, CLK2, D0=46."),
        ("Camera not working", "Reseat cable, enable OPI PSRAM, select sensor, and start at low resolution."),
        ("Random resets", "Use stable USB power, reduce peripheral load, and check shared pins."),
    ], [49 * mm, CW - 49 * mm], RED), Spacer(1, 9), callout("3.3 V logic", "ESP32-S3 GPIO is not 5 V tolerant. Confirm peripheral logic levels before connection.", RED, HexColor("#FDECEC")), Spacer(1, 6), callout("More help", "See docs/guides and docs/troubleshooting in the repository. Compare wiring against the exact sketch being compiled.", CYAN, HexColor("#E8F4FB"))]

    s += [PageBreak(), section(7, "Important Notes", PURPLE), Spacer(1, 4),
          p("The repository contains useful examples and wiring guidance, but several descriptions were written at different stages of the project and do not always agree. The notes below preserve those uncertainties so users can distinguish demonstrated software behavior from physical-board details that still need confirmation.")]
    s += [cards([
        ("TFT signal order", "README/header and working-example assignments differ. The working example uses MOSI43 and SCLK44.", ORANGE),
        ("SD mode", "Despite some 4-bit wording, executable examples initialize SD_MMC in 1-bit mode.", GREEN),
        ("Camera mapping", "The camera guide differs from repeated examples and the central pin header.", PURPLE),
        ("Battery charging", "Charging is claimed in the main README but contradicted by base-versus-Pro documentation.", RED),
        ("Power details", "Regulator part number, rail tolerances, charger IC, connector, and charge current are not confirmed.", BLUE),
        ("Engineering files", "Schematics, PCB files, connector drawings, and compliance data are not provided.", CYAN),
    ]), Spacer(1, 8), callout("Hardware design rule", "Verify disputed routing and connector orientation on the physical board or an official production schematic before designing external hardware.", RED, HexColor("#FDECEC")), Spacer(1, 10)]
    s += [p("Resources", "h2"), table(["Resource", "Repository path"], [
        ("Main repository", "github.com/ocean-labz/OceanLabz-AI-Explorer-S3-Board"), ("Getting started", "docs/getting-started/"),
        ("Peripheral guides", "docs/guides/"), ("Troubleshooting", "docs/troubleshooting/README.md"),
        ("Examples", "examples/README.md"), ("License", "MIT License - see LICENSE"),
    ], [48 * mm, CW - 48 * mm], TEAL), Spacer(1, 8), callout("Document scope", "This is a colorful quick-reference adaptation of the repository README, not a production schematic or certified hardware datasheet.", BLUE, HexColor("#E8F4FB"))]
    return s


def main():
    for image_path in (BOARD_IMAGE, BOARD_BACK_IMAGE):
        if not image_path.exists():
            raise FileNotFoundError(f"Required board image not found: {image_path}")
    frame = Frame(16 * mm, 17 * mm, CW, H - 45 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc = BaseDocTemplate(str(OUT), pagesize=A4, title="OceanLabz AI Explorer S3 Board", author="OceanLabz")
    doc.addPageTemplates([PageTemplate(id="cover", frames=[frame], onPage=cover, autoNextPageTemplate="body"), PageTemplate(id="body", frames=[frame], onPage=page)])
    doc.build(story())
    print(f"Created: {OUT}")


if __name__ == "__main__":
    main()
