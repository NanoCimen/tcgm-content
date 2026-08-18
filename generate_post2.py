from PIL import Image, ImageDraw, ImageFont
import numpy as np

# ============================================================
# CONFIG
# ============================================================

WIDTH = 1080
HEIGHT = 1350

BG = (10, 10, 10)          # #0A0A0A
WHITE = (250, 250, 250)
GREEN = (0, 229, 89)       # #00E559
GRAY = (150, 150, 150)

LOGO_PATH = "Solo-logo.png"
OUTPUT_PATH = "tcgrd_manifesto.png"

# Change these paths if necessary
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_MONO = "C:/Windows/Fonts/consola.ttf"


# ============================================================
# 1. BACKGROUND
# ============================================================

canvas = Image.new(
    "RGBA",
    (WIDTH, HEIGHT),
    (*BG, 255)
)


# ============================================================
# 2. SUBTLE GRAIN
# ============================================================

# Very subtle monochrome grain
noise = np.random.normal(
    0,
    2.2,
    (HEIGHT, WIDTH, 1)
)

base = np.array(canvas).astype(np.float32)

base[:, :, :3] += noise

base = np.clip(base, 0, 255).astype(np.uint8)

canvas = Image.fromarray(base, "RGBA")


# ============================================================
# 3. LOAD EXACT LOGO
# ============================================================

logo = Image.open(LOGO_PATH).convert("RGBA")

logo_width = 125

scale = logo_width / logo.width
logo_height = int(logo.height * scale)

logo = logo.resize(
    (logo_width, logo_height),
    Image.Resampling.LANCZOS
)

# Small top-left placement
logo_x = 70
logo_y = 55

canvas.alpha_composite(
    logo,
    (logo_x, logo_y)
)


# ============================================================
# 4. TYPOGRAPHY
# ============================================================

headline_font = ImageFont.truetype(
    FONT_BOLD,
    92
)

mono_font = ImageFont.truetype(
    FONT_MONO,
    27
)

draw = ImageDraw.Draw(canvas)


# ============================================================
# 5. HEADLINE
# ============================================================

# The different line lengths intentionally create
# the editorial / poster-style composition.

lines = [
    "El mercado",
    "de TCG",
    "más confiable",
    "de",
    "República",
    "Dominicana"
]

x = 70
y = 235

line_gap = 4

for line in lines:

    bbox = draw.textbbox(
        (0, 0),
        line,
        font=headline_font
    )

    height = bbox[3] - bbox[1]

    draw.text(
        (x, y),
        line,
        font=headline_font,
        fill=WHITE
    )

    y += height + line_gap


# ============================================================
# 6. GREEN UNDERLINE
# ============================================================

# Underline beneath "confiable"

underline_x = 395
underline_y = 765

underline_width = 645
underline_height = 10

draw.rectangle(
    [
        underline_x,
        underline_y,
        underline_x + underline_width,
        underline_y + underline_height
    ],
    fill=GREEN
)


# ============================================================
# 7. FOOTER
# ============================================================

footer = "Ya disponible · tcgrd.com"

draw.text(
    (70, 1250),
    footer,
    font=mono_font,
    fill=GRAY
)


# ============================================================
# 8. EXPORT
# ============================================================

canvas = canvas.convert("RGB")

canvas.save(
    OUTPUT_PATH,
    quality=100,
    dpi=(300, 300)
)

print(f"Created: {OUTPUT_PATH}")
