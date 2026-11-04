"""Round 2: three layouts inside Vitrina de producto, same copy, two slides each. Throwaway."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from lib import ui
from lib.draw import H, S, W, Slide, inter, mono, perspective, rounded, window

OUT = HERE / "round2"
URL = "tcgrd.yap.net.do"
GREEN, BG = "#00e559", "#031009"

KICKER = "Vende en Tcg.rd"
HOOK = "Cómo vender tus *cartas* en Tcg.rd"
HOOK_SUB = "En 3 pasos, con tus precios en RD$."
SWIPE = "Desliza"
BODY = "Así de *sencillo*"
BODY_SUB = "Pones tu precio en RD$. Los coleccionistas te compran o te hacen una oferta."
STEPS = [("1. Sube", "Foto y precio"), ("2. Recibe", "Ofertas en RD$"), ("3. Cierra", "Por WhatsApp")]


ROWS = [("Slowpoke", "Fossil", 150), ("Meowth", "Phantasmal Flames", 1200), ("Slakoth", "Surging Sparks", 669)]


def scale(width_final, css_width):
    return width_final * S / css_width


def list_window(width, css_width, count, hover=0, url=URL):
    k = scale(width, css_width)
    return window(ui.listing(k, css_width, ROWS[:count], hover=hover), width, url)


def card_slot(width, angle):
    """Empty slot where Alejandro's own card photo goes. Review only, never posted."""
    h = round(width * 88 / 63)
    ramp = Image.linear_gradient("L").resize((width * S, h * S))
    face = Image.composite(Image.new("RGB", ramp.size, (17, 24, 39)), Image.new("RGB", ramp.size, (31, 41, 55)), ramp)
    d = ImageDraw.Draw(face)
    d.text((face.width // 2, face.height // 2), "Foto de\ntu carta", font=mono(width / 11, "b"), fill=(156, 163, 175),
           anchor="mm", align="center")
    face = rounded(face, 20, outline=(255, 255, 255, 60), width=2)
    pad = 60 * S
    canvas = Image.new("RGBA", (face.width + 2 * pad, face.height + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new("L", canvas.size, 0)
    shadow.paste(face.getchannel("A").point(lambda v: v * 0.75), (pad, pad + 14 * S))
    canvas.paste((0, 0, 0, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(22 * S)))
    canvas.alpha_composite(face, (pad, pad))
    return canvas.rotate(angle, Image.BICUBIC, expand=True), pad


def bloom(s, left=True):
    corner, opposite = ((0, 0), (W, H)) if left else ((W, 0), (0, H))
    s.light(*corner, 860, "#008f4a", 0.9)
    s.light(*corner, 540, GREEN, 0.75)
    s.light(*corner, 250, "#eafff4", 0.95)
    s.light(*opposite, 560, "#00c9a0", 0.34)


def logo(s, x, y, w):
    mark = Image.open(ROOT.parent / "Solo-logo.png").convert("RGBA")
    s.layer(mark.resize((w * S, round(w * mark.height / mark.width) * S), Image.LANCZOS), x, y)


def foot(s, swipe=True):
    if swipe:
        w = s.label(SWIPE, 64, 1296, mono(26, "b"), "#ffffff", tracking=0.22)
        s.chevrons(64 + w + 22, 1287, 20, GREEN)
    s.label("@tcg.rd", -64, 1296, mono(26, "m"), "#d1d5db", tracking=0.02, align="right", width=W)


def cover_text(s, y):
    s.label(KICKER, 66, y, mono(30, "b"), GREEN, tracking=0.03)
    bottom = s.rich(HOOK, 60, y + 18, 960, inter, 100, accent=GREEN, tracking=-0.04, leading=1.04, max_lines=2)
    return s.rich(HOOK_SUB, 62, bottom + 6, 950, lambda z: mono(z, "r"), 33, fill="#e5e7eb", tracking=-0.01, max_lines=1)


def body_text(s, y):
    bottom = s.rich(BODY, 60, y, 960, lambda z: inter(z, 800), 96, accent=GREEN, tracking=-0.035, max_lines=1)
    return s.rich(BODY_SUB, 62, bottom + 8, 950, lambda z: inter(z, 400), 39, tracking=-0.02, leading=1.16, max_lines=3)


def boxes(s, y):
    for i, (label, value) in enumerate(STEPS):
        x = 62 + i * 324
        s.card((x, y, x + 308, y + 142), radius=16, fill=(255, 255, 255, 14), outline=(255, 255, 255, 50), width=1.5)
        s.label(label, x + 22, y + 54, inter(29, 500), "#d1d5db", tracking=-0.01)
        s.label(value, x + 22, y + 108, inter(34, 800), "#ffffff", tracking=-0.025)
    return y + 142


def layout1_a(s):
    bloom(s, left=False)
    frame = list_window(980, 426, 2)
    s.layer(perspective(frame, [(50, 440), (1040, 410), (1050, 880), (40, 895)]), 0, 0)
    logo(s, 64, 40, 70)
    face, pad = card_slot(300, -5)
    s.layer(face, 690 - pad / S, 36 - pad / S)
    cover_text(s, 945)
    foot(s)


def layout1_b(s):
    bloom(s, left=True)
    s.layer(ui.offer_modal(scale(800, 448), "Slowpoke", "Fossil", 135), 140, 40)
    y = body_text(s, 790)
    boxes(s, y + 20)
    foot(s, swipe=False)


def layout2_a(s):
    bloom(s, left=False)
    logo(s, 64, 40, 70)
    row = ui.listing_row(scale(1000, 372), 372, 1, *ROWS[0], hover=True, last=True)
    s.card((36, 640, 1044, 640 + row.height / S + 8), radius=20, fill=(10, 10, 10, 255), outline=(0, 229, 89, 255), width=3)
    s.layer(rounded(row, 16), 40, 644)
    face, pad = card_slot(430, -5)
    s.layer(face, 330 - pad / S, 40 - pad / S)
    cover_text(s, 945)
    foot(s)


def layout2_b(s):
    bloom(s, left=True)
    s.layer(list_window(1000, 351, 2), 40, 50)
    y = body_text(s, 690)
    boxes(s, y + 24)
    foot(s, swipe=False)


def layout3_a(s):
    bloom(s, left=False)
    s.label(KICKER, 66, 92, mono(30, "b"), GREEN, tracking=0.03)
    bottom = s.rich(HOOK, 60, 110, 960, inter, 100, accent=GREEN, tracking=-0.04, leading=1.04, max_lines=2)
    y = s.rich(HOOK_SUB, 62, bottom + 6, 950, lambda z: mono(z, "r"), 33, fill="#e5e7eb", tracking=-0.01, max_lines=1)
    top = int(y) + 30
    s.layer(list_window(960, 426, 2), 60, top)
    face, pad = card_slot(280, -4)
    s.layer(face, 400 - pad / S, top + 420 - pad / S)
    foot(s)


def layout3_b(s):
    bloom(s, left=False)
    y = body_text(s, 90) + 54
    for piece in (ui.subir_cartas(scale(560, 180)), ui.offer_field(scale(860, 402), 135), ui.whatsapp(scale(760, 200))):
        s.layer(piece, (W - piece.width / S) / 2, y)
        y += piece.height / S + 44
    boxes(s, y + 20)
    foot(s, swipe=False)


LAYOUTS = [
    ("A Carta al frente", layout1_a, layout1_b),
    ("B Carta grande y precio", layout2_a, layout2_b),
    ("C Titular arriba", layout3_a, layout3_b),
]


def render():
    columns = []
    for n, (name, first, second) in enumerate(LAYOUTS, start=1):
        pair = []
        for m, fn in enumerate((first, second), start=1):
            s = Slide(BG)
            fn(s)
            pair.append(s.save(OUT / f"layout-{'abc'[n - 1]}-slide-{m}.png"))
        columns.append((name, pair))
    tw, th, gap, top = 540, 675, 28, 90
    sheet = Image.new("RGB", (len(columns) * (tw + gap) + gap, top + 2 * th + 3 * gap), (34, 35, 36))
    d = ImageDraw.Draw(sheet)
    for i, (name, pair) in enumerate(columns):
        x = gap + i * (tw + gap)
        d.text((x, 30), name, font=mono(16, "b"), fill=(255, 255, 255))
        for j, slide in enumerate(pair):
            sheet.paste(slide.resize((tw, th), Image.LANCZOS), (x, top + j * (th + gap)))
    sheet.save(OUT / "overview.png")


if __name__ == "__main__":
    render()
    print("done")
