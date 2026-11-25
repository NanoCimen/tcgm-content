"""Every token of the locked look, Vitrina de producto. Final pixels. Brand colours come from tcgrd_brand.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_brand = json.loads((ROOT.parent / "marca" / "tcgrd_brand.json").read_text(encoding="utf-8"))

GREEN = _brand["colors"]["brand_green"]["hex"]
HANDLE = _brand["meta"]["instagram_handle"]
SITE = "tcgrd.yap.net.do"
LOGO = ROOT.parent / "marca" / "Solo-logo.png"

BG = "#031009"
WHITE = "#ffffff"
SOFT = "#e5e7eb"
MUTED = "#d1d5db"

# Green light from the top right, a softer lift at the bottom left. Headlines stay readable on the dark side.
BLOOM = [
    ((1080, 0), 860, "#008f4a", 0.90),
    ((1080, 0), 540, GREEN, 0.75),
    ((1080, 0), 250, "#eafff4", 0.95),
    ((0, 1350), 560, "#00c9a0", 0.34),
]

# Body slides keep the headline zone dark, so the green accent stays readable to the right edge of the text.
BODY_BLOOM = [
    ((1080, 0), 430, "#008f4a", 0.75),
    ((1080, 0), 190, GREEN, 0.70),
    ((1080, 0), 90, "#eafff4", 0.90),
    ((1150, 760), 460, "#008f4a", 0.50),
    ((0, 1350), 560, "#00c9a0", 0.34),
]

GLASS_FILL = (255, 255, 255, 14)
GLASS_LINE = (255, 255, 255, 50)
GLASS_RADIUS = 16
CALLOUT_LINE = (0, 229, 89, 255)
CALLOUT_RADIUS = 20
SCRIM = (3, 16, 9)

MARGIN = 62
CONTENT_W = 956
LOGO_XY, LOGO_W = (64, 40), 70
FOOT_Y = 1296
GAP = 20
MIN_FILL = 0.5  # a visual below this share of its zone gets a lint warning

COVER_TEXT_Y = 945
COVER_HEAD = 100
COVER_SUB = 33
COVER_KICKER = 30
COVER_CARD_W, COVER_CARD_X, COVER_CARD_Y, COVER_CARD_ANGLE = 430, 330, 40, -5
COVER_ROW_Y = 640
COVER_ROW_GAP = 64  # from the callout's bottom to the kicker's baseline
COVER_LOGO_W, COVER_LOGO_Y = 620, 190
LOGO_FROM, LOGO_TO, LOGO_EDGE = (0, 255, 151), (0, 255, 225), 90  # BRAND.md mint gradient; edge in source alpha
ROW_CSS_W = 372

HEAD_TOP = 90
HEAD_SIZE = 96
HEAD_MIN = 56
BODY_SUB = 39
TAKEAWAY_BASELINE = 1232
TAKEAWAY_SIZE = 39
BOXES_BOTTOM = 1240
BOX_H = 142
LIST_CSS_W = 351
WINDOW_W = 1000
