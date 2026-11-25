"""Tcg.rd interface pieces redrawn from the TCGM source. See assets/ui/SOURCES.md.

Sizes are the site's CSS pixels. k is output pixels per CSS pixel. Every function returns an RGBA image.
"""

import io
from pathlib import Path

import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont, ImageOps

from lib.draw import S as _S, inter as _inter, rounded as _rounded

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT.parent / "marca" / "fonts"
ICONS = ROOT / "assets" / "ui" / "icons"

BRAND = (0, 229, 89, 255)  # tailwind.config.ts colors.brand
PAGE = (10, 10, 10, 255)  # app default background
HOVER = (255, 255, 255, 8)  # hover:bg-white/[0.03]
MODAL = (17, 17, 17, 255)  # bg-[#111]
FIELD = (26, 26, 26, 255)  # bg-[#1a1a1a]
HAIRLINE = (255, 255, 255, 23)  # border-white/[0.09]
WHATSAPP = (37, 211, 102, 255)  # #25D366
WHATSAPP_BORDER = (37, 211, 102, 77)  # #25D366/30
WHITE = (255, 255, 255, 255)
BLACK = (0, 0, 0, 255)
GRAY_400, GRAY_500, GRAY_600 = (156, 163, 175, 255), (107, 114, 128, 255), (75, 85, 99, 255)
GRAY_700, GRAY_800, GRAY_900 = (55, 65, 81, 255), (31, 41, 55, 255), (17, 24, 39, 255)
_WEIGHTS = {400: "Regular", 500: "Medium", 700: "Bold", 800: "ExtraBold"}
_AA = 3


def rd(amount):
    """es-DO price, whole pesos: 1200 -> RD$1,200."""
    return f"RD${amount:,.0f}"


def _font(size, weight, k):
    path = FONTS / f"JetBrainsMono-{_WEIGHTS[weight]}.ttf"
    return ImageFont.truetype(str(path), size * k) if path.exists() else ImageFont.load_default(size * k)


def width_of(text_value, size, weight):
    return _font(size, weight, 8).getlength(text_value) / 8


def _truncate(value, room, size, weight):
    if width_of(value, size, weight) <= room:
        return value
    while value and width_of(value + "...", size, weight) > room:
        value = value[:-1]
    return value.rstrip() + "..."


def _tint(im, mask, color, at):
    layer = Image.new("RGBA", mask.size, color[:3] + (0,))
    layer.putalpha(mask.point(lambda v: v * color[3] / 255))
    im.alpha_composite(layer, at)


def box(im, x, y, w, h, r, k, fill=None, border=None, bw=1):
    """Anti-aliased rounded box that blends over what is already there. Border sits inside, like CSS."""
    pw, ph = round(w * k), round(h * k)
    outer = Image.new("L", (pw * _AA, ph * _AA), 0)
    ImageDraw.Draw(outer).rounded_rectangle([0, 0, outer.width - 1, outer.height - 1], radius=r * k * _AA, fill=255)
    inner = Image.new("L", outer.size, 0)
    inset = round(bw * k * _AA) if border else 0
    ImageDraw.Draw(inner).rounded_rectangle([inset, inset, outer.width - 1 - inset, outer.height - 1 - inset],
                                            radius=max(r * k * _AA - inset, 0), fill=255)
    outer, inner = outer.resize((pw, ph), Image.LANCZOS), inner.resize((pw, ph), Image.LANCZOS)
    at = (round(x * k), round(y * k))
    if fill:
        _tint(im, inner, fill, at)
    if border:
        ring = np.clip(np.asarray(outer, dtype=np.int16) - np.asarray(inner, dtype=np.int16), 0, 255).astype(np.uint8)
        _tint(im, Image.fromarray(ring), border, at)


def text(im, x, y, line_h, value, size, weight, color, k, right=False):
    """One line of text, vertically centred in its CSS line box."""
    font = _font(size, weight, k)
    px = x * k - (font.getlength(value) if right else 0)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text((px, (y + line_h / 2) * k), value, font=font, fill=255, anchor="lm")
    _tint(im, mask, color, (0, 0))


def icon(im, name, x, y, size, color, k, stroke=2):
    svg = (ICONS / f"{name}.svg").read_text(encoding="utf-8")
    svg = svg.replace("currentColor", "#%02x%02x%02x" % color[:3]).replace('stroke-width="2"', f'stroke-width="{stroke}"')
    png = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=round(size * k))))).convert("RGBA")
    im.alpha_composite(png, (round(x * k), round(y * k)))


def _canvas(w, h, k):
    return Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))


def _button(label, icon_name, size, line_h, px, py, gap, icon_size, radius, k, fill, color, border=None, stroke=2):
    w = px * 2 + icon_size + gap + width_of(label, size, 700)
    h = py * 2 + line_h
    im = _canvas(w, h, k)
    box(im, 0, 0, w, h, radius, k, fill=fill, border=border)
    icon(im, icon_name, px, (h - icon_size) / 2, icon_size, color, k, stroke)
    text(im, px + icon_size + gap, py, line_h, label, size, 700, color, k)
    return im


def comprar(k, compact=False):
    """Compact is the phone row (px-2 py-1 rounded). Default is the desktop row (px-3 py-2 rounded-lg)."""
    if compact:
        return _button("Comprar", "zap", 12, 16, 8, 4, 4, 12, 4, k, BRAND, BLACK)
    return _button("Comprar", "zap", 12, 16, 12, 8, 6, 12, 8, k, BRAND, BLACK)


def subir_cartas(k):
    return _button("Subir cartas", "plus", 14, 20, 16, 10, 8, 16, 8, k, BRAND, BLACK, stroke=2.5)


def whatsapp(k, label="Escribir al comprador por WhatsApp"):
    return _button(label, "message-circle", 12, 16, 12, 6, 6, 12, 8, k, None, WHATSAPP, border=WHATSAPP_BORDER)


def _thumb(im, x, y, w, h, k, image=None, radius=4):
    """CardThumbnail: the image if there is one, else its dark gradient placeholder."""
    pw, ph = round(w * k), round(h * k)
    if image is None:
        ramp = Image.linear_gradient("L").resize((pw, ph))
        face = Image.composite(Image.new("RGB", (pw, ph), GRAY_900[:3]), Image.new("RGB", (pw, ph), GRAY_800[:3]), ramp)
    else:
        face = ImageOps.fit(image.convert("RGB"), (pw, ph), Image.LANCZOS)
    face = face.convert("RGBA")
    mask = Image.new("L", (pw * _AA, ph * _AA), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, mask.width - 1, mask.height - 1], radius=radius * k * _AA, fill=255)
    face.putalpha(mask.resize((pw, ph), Image.LANCZOS))
    im.alpha_composite(face, (round(x * k), round(y * k)))


VARIANT_SHORT = {"Illustration Rare": "IR", "Special Illustration Rare": "SIR", "Hyper Rare / Rainbow": "Hyper Rare"}
# lib/cards/constants.ts VARIANT_BADGE_STYLES as (fill, text, border). Tailwind amber-900/40, amber-400, amber-800...
VARIANT_BADGE = {
    "Illustration Rare": ((120, 53, 15, 102), (251, 191, 36, 255), (146, 64, 14, 255)),
    "Special Illustration Rare": ((120, 53, 15, 102), (245, 158, 11, 255), (180, 83, 9, 255)),
    "Holo": ((22, 78, 99, 102), (34, 211, 238, 255), (21, 94, 117, 255)),
    "Reverse Holo": ((88, 28, 135, 102), (192, 132, 252, 255), (107, 33, 168, 255)),
    "Full Art": ((30, 58, 138, 102), (96, 165, 250, 255), (30, 64, 175, 255)),
}
_GRAY_BADGE = (GRAY_800, GRAY_400, GRAY_700)


def _clamp2(value, room, size, weight):
    """CSS line-clamp-2 with break-words: up to two lines, the second truncated."""
    if width_of(value, size, weight) <= room:
        return [value]
    words, first = value.split(), ""
    for i, word in enumerate(words):
        if first and width_of(first + " " + word, size, weight) > room:
            return [first, _truncate(" ".join(words[i:]), room, size, weight)]
        first = (first + " " + word).strip()
    return [_truncate(value, room, size, weight)]


def listing_row(k, width, index, name, set_name, price, image=None, hover=False, last=False, variant=None, lang="EN", own=False):
    """MobileCardRow: number, thumbnail, name (two lines at most), set, then the rarity badge and language, and price over
    Comprar. Price is whole pesos. variant None or "Regular" draws no badge, like the site."""
    room = width - 104 - 12 - width_of(rd(price), 16, 700) - 12
    names = _clamp2(name, room, 14, 700)
    line = 19.25  # text-sm leading-snug
    badge = bool(variant) and variant != "Regular"
    content = len(names) * line + 16 + 4 + (22 if badge else 16)
    h = max(64, content) + 24
    im = _canvas(width, h + (0 if last else 1), k)
    box(im, 0, 0, width, h + (0 if last else 1), 0, k, fill=PAGE)
    if hover:
        box(im, 0, 0, width, h, 0, k, fill=HOVER)
    text(im, 12, h / 2 - 8, 16, str(index), 12, 400, GRAY_600, k)
    _thumb(im, 44, (h - 64) / 2, 48, 64, k, image)
    y = (h - content) / 2
    for part in names:
        text(im, 104, y, line, part, 14, 700, BRAND if hover else WHITE, k)
        y += line
    text(im, 104, y, 16, _truncate(set_name, room, 12, 400), 12, 400, GRAY_500, k)
    y += 16 + 4
    x = 104
    if badge:
        label = VARIANT_SHORT.get(variant, variant)
        fill, color, border = VARIANT_BADGE.get(variant, _GRAY_BADGE)
        bw = 8 + 2 + width_of(label, 11, 700)
        box(im, x, y, bw, 22, 4, k, fill=fill, border=border)
        text(im, x + 5, y + 3, 16, label, 11, 700, color, k)
        x += bw + 8
    text(im, x, y + (3 if badge else 0), 16, lang, 12, 400, GRAY_600, k)
    side = 24 + 4 + 24  # price line, space-y-1, Comprar
    top = (h - side) / 2
    text(im, width - 12, top, 24, rd(price), 16, 700, WHITE, k, right=True)
    if own:  # the seller's own card: status dot and label, never Comprar
        label_w = width_of("Disponible", 12, 400)
        text(im, width - 12, top + 32, 16, "Disponible", 12, 400, GRAY_600, k, right=True)
        box(im, width - 12 - label_w - 4 - 8, top + 36, 8, 8, 4, k, fill=(74, 222, 128, 255))  # bg-green-400
    else:
        button = comprar(k, compact=True)
        im.alpha_composite(button, (round((width - 12) * k) - button.width, round((top + 28) * k)))
    if not last:
        box(im, 0, h, width, 1, 0, k, fill=GRAY_900)
    return im


def listing(k, width, rows, hover=None):
    """Stack of rows, each (name, set_name, price, image, variant). hover is the index of the highlighted row."""
    parts = [listing_row(k, width, i + 1, *row[:4], hover=(i == hover), last=(i == len(rows) - 1),
                         variant=row[4] if len(row) > 4 else None) for i, row in enumerate(rows)]
    im = Image.new("RGBA", (parts[0].width, sum(p.height for p in parts)), (0, 0, 0, 0))
    y = 0
    for part in parts:
        im.alpha_composite(part, (0, y))
        y += part.height
    return im


WA_SELLER, WA_BUYER = "Escribir al comprador por WhatsApp", "Escribir al vendedor por WhatsApp"


def _plain_button(k, label, color, fill=None, border=None, icon_name=None):
    """Dashboard small button: text-xs font-bold px-3 py-1.5 rounded-lg, icon w-3 and gap-1.5 when it has one."""
    if icon_name:
        return _button(label, icon_name, 12, 16, 12, 6, 6, 12, 8, k, fill, color, border=border)
    w, h = 24 + width_of(label, 12, 700), 28
    im = _canvas(w, h, k)
    box(im, 0, 0, w, h, 8, k, fill=fill, border=border)
    text(im, 12, 6, 16, label, 12, 700, color, k)
    return im


def accepted_offer(k, width, name, set_name, price, image=None, role="seller"):
    """Dashboard OfferCard while the deal is reserved. Seller: WhatsApp to the buyer and Confirmar entrega. Buyer:
    WhatsApp to the seller and Ver carta. Left out: the other person's name and date, and the seller's Cancelar venta."""
    room = width - 88 - 16
    first = whatsapp(k, WA_SELLER if role == "seller" else WA_BUYER)
    second = (_plain_button(k, "Confirmar entrega", (209, 213, 219, 255), fill=(255, 255, 255, 13),
                            border=(255, 255, 255, 26), icon_name="check-check") if role == "seller"
              else _plain_button(k, "Ver carta", GRAY_400, border=(255, 255, 255, 26)))
    wrap = (first.width + second.width) / k + 8 > room  # flex-wrap
    h = 92 + 28 + (36 if wrap else 0) + 16
    im = _canvas(width, h, k)
    box(im, 0, 0, width, h, 16, k, fill=(17, 17, 17, 255), border=(255, 255, 255, 26))
    _thumb(im, 16, 16, 56, 80, k, image, radius=8)
    x = 88
    badge_w = 16 + width_of("Reservada", 11, 700)
    box(im, width - 16 - badge_w, 16, badge_w, 20, 10, k, fill=(0, 229, 89, 26), border=(0, 229, 89, 51))
    text(im, width - 16 - badge_w + 8, 18, 16, "Reservada", 11, 700, BRAND, k)
    text(im, x, 16, 20, _truncate(name, room - badge_w - 8, 14, 700), 14, 700, WHITE, k)
    text(im, x, 36, 16, set_name, 11, 400, GRAY_500, k)
    text(im, x, 60, 20, rd(price), 14, 700, WHITE, k)
    im.alpha_composite(first, (round(x * k), round(92 * k)))
    if wrap:
        im.alpha_composite(second, (round(x * k), round(128 * k)))
    else:
        im.alpha_composite(second, (round(x * k) + first.width + round(8 * k), round(92 * k)))
    return im


def offer_field(k, offer, width=400):
    """Focused amount input: autoFocus gives it the brand border and ring on the real site."""
    im = _canvas(width + 2, 52, k)
    box(im, 0, 0, width + 2, 52, 9, k, border=(0, 229, 89, 51))
    box(im, 1, 1, width, 50, 8, k, fill=FIELD, border=BRAND)
    text(im, 17, 16, 20, "RD$", 14, 700, GRAY_500, k)
    text(im, 50, 16, 20, f"{offer:,.0f}", 14, 400, WHITE, k)
    return im


def offer_modal(k, card_name, set_name, offer, list_price=None):
    """The "Hacer una oferta" dialog, with the "precio de lista" hint when list_price is given."""
    w, h = 448, 382
    inner = w - 48
    im = _canvas(w, h, k)
    box(im, 0, 0, w, h, 24, k, fill=MODAL, border=HAIRLINE)
    text(im, 24, 24, 24, "Hacer una oferta", 16, 800, WHITE, k)
    text(im, 24, 50, 16, f"{card_name} · {set_name}", 12, 400, GRAY_500, k)
    icon(im, "x", w - 44, 35, 20, GRAY_600, k)
    y = 86
    text(im, 24, y, 16, "Tu oferta (RD$)", 12, 700, GRAY_400, k)
    if list_price is not None:
        x = 24 + width_of("Tu oferta (RD$)", 12, 700) + 4
        text(im, x, y, 16, f"· precio de lista: {rd(list_price)}", 12, 400, GRAY_600, k)
    im.alpha_composite(offer_field(k, offer, inner - 2), (round(24 * k), round((y + 24) * k)))
    y += 92
    text(im, 24, y, 16, "Mensaje (opcional)", 12, 700, GRAY_400, k)
    box(im, 24, y + 24, inner, 86, 8, k, fill=FIELD, border=GRAY_700)
    text(im, 41, y + 37, 20, "¿Algo que el vendedor deba saber?", 14, 400, GRAY_600, k)
    y += 126
    half = (inner - 8) / 2
    box(im, 24, y, half, 50, 8, k, border=HAIRLINE)
    text(im, 24 + (half - width_of("Cancelar", 14, 500)) / 2, y + 15, 20, "Cancelar", 14, 500, GRAY_500, k)
    box(im, 24 + half + 8, y, half, 50, 8, k, fill=BRAND)
    text(im, 24 + half + 8 + (half - width_of("Enviar oferta", 14, 700)) / 2, y + 15, 20, "Enviar oferta", 14, 700, BLACK, k)
    return im


WA_BG, WA_BAR, WA_IN, WA_OUT = (11, 20, 26, 255), (32, 44, 51, 255), (32, 44, 51, 255), (0, 92, 75, 255)
WA_TEXT, WA_MUTED, WA_TIME_OUT, WA_READ = (233, 237, 239, 255), (134, 150, 160, 255), (160, 200, 190, 255), (83, 189, 235, 255)


def _chat_lines(value, room, size):
    """Wrap a WhatsApp message. *word* is bold, as WhatsApp shows it. Returns lines of (word, bold, width), and the gap."""
    regular, bold = _inter(size, 400), _inter(size, 700)
    gap = regular.getlength(" ") / _S
    lines = []
    for paragraph in value.split("\n"):
        line, used, open_bold = [], 0, False
        for raw in paragraph.split():  # a *bold span* can cover several words
            is_bold = open_bold or raw.startswith("*")
            if raw.count("*") % 2:
                open_bold = not open_bold
            word = raw.replace("*", "")
            w = (bold if is_bold else regular).getlength(word) / _S
            if line and used + gap + w > room:
                lines.append(line)
                line, used = [], 0
            used += (gap if line else 0) + w
            line.append((word, is_bold, w))
        lines.append(line)
    return lines, gap


def whatsapp_chat(width, contact, status, messages, size=34):
    """A WhatsApp chat, dark theme. Width is in final pixels; the result is at 2x like every other piece.
    The opening message is what lib/marketplace/whatsapp.ts writes. See assets/ui/SOURCES.md."""
    pad, bar, room = 24, 118, width * 0.78
    pad_x, pad_y, gap_y = 24, 16, 14
    line_h = size * 1.3
    time_size = size * 0.62
    time_font = _inter(time_size, 400)
    laid = []
    y = bar + pad
    for i, msg in enumerate(messages):
        mine = msg.get("from") == "me"
        lines, gap = _chat_lines(msg["text"], room - 2 * pad_x, size)
        widths = [sum(w for _, _, w in ln) + gap * max(len(ln) - 1, 0) for ln in lines]
        stamp = time_font.getlength(msg["time"]) / _S + (46 if mine else 0)
        inline = widths[-1] + 24 + stamp <= room - 2 * pad_x
        blanks = sum(1 for ln in lines if not ln)
        text_h = (len(lines) - blanks) * line_h + blanks * line_h * 0.55
        h = 2 * pad_y + text_h + (0 if inline else time_size * 1.3)
        w = 2 * pad_x + max(max(widths), widths[-1] + 24 + stamp if inline else stamp)
        new_side = i == 0 or (messages[i - 1].get("from") == "me") != mine
        if i:
            y += gap_y + 8 if new_side else gap_y
        laid.append((msg, mine, lines, gap, w, h, y, new_side))
        y += h
    total = y + pad + 6

    k = _S
    im = Image.new("RGBA", (round(width * k), round(total * k)), WA_BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width * k, bar * k], fill=WA_BAR)
    mid = bar / 2
    d.line([(44 * k, (mid - 17) * k), (27 * k, mid * k), (44 * k, (mid + 17) * k)], fill=WA_TEXT, width=round(4.5 * k),
           joint="curve")
    r = 39
    box(im, 66, mid - r, 2 * r, 2 * r, r, k, fill=(106, 123, 133, 255))
    d.text(((66 + r) * k, mid * k), contact[0].upper(), font=_inter(38, 700), fill=WHITE, anchor="mm")
    d.text((164 * k, (mid - 19) * k), contact, font=_inter(38, 700), fill=WA_TEXT, anchor="lm")
    d.text((164 * k, (mid + 22) * k), status, font=_inter(27, 400), fill=WA_MUTED, anchor="lm")
    for msg, mine, lines, gap, w, h, y, new_side in laid:
        x = width - pad - w if mine else pad
        fill = WA_OUT if mine else WA_IN
        box(im, x, y, w, h, 16, k, fill=fill)
        if new_side:  # the bubble's tail
            tip = x + w + 15 if mine else x - 15
            base = x + w - 16 if mine else x + 16
            d.polygon([(tip * k, y * k), (base * k, y * k), (base * k, (y + 24) * k)], fill=fill)
        ty = y + pad_y
        for line in lines:
            if not line:
                ty += line_h * 0.55
                continue
            tx = x + pad_x
            for word, is_bold, ww in line:
                d.text((tx * k, (ty + line_h / 2) * k), word, font=_inter(size, 700 if is_bold else 400), fill=WA_TEXT,
                       anchor="lm")
                tx += ww + gap
            ty += line_h
        right = x + w - pad_x
        base_y = y + h - pad_y - time_size * 0.55
        if mine:  # read ticks
            for offset in (0, 13):
                cx = right - 30 + offset
                d.line([((cx - 8) * k, base_y * k), ((cx - 1) * k, (base_y + 8) * k), ((cx + 13) * k, (base_y - 8) * k)],
                       fill=WA_READ, width=round(3 * k), joint="curve")
            right -= 46
        d.text((right * k, base_y * k), msg["time"], font=time_font, fill=WA_TIME_OUT if mine else WA_MUTED, anchor="rm")
    im = _rounded(im, 34)
    box(im, 0, 0, width, total, 34, k, border=(255, 255, 255, 40), bw=1.5)
    return im
