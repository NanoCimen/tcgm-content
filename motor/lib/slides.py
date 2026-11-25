"""One render function per slide type, in the locked look. Layout values live in lib/theme.py."""

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from lib import theme as T
from lib import ui
from lib.draw import H, S, W, Slide, cover, inter, load, mono, rounded, window
from lib.spec import master, resolve


class Context:
    def __init__(self, spec, folder):
        self.handle = spec.get("handle", T.HANDLE)
        self.total = len(spec.get("slides", []))
        self.reel = spec.get("format") == "reel"  # no swipe hint: a reel plays on its own
        self.folder = folder

    def image(self, path):
        return load(master(resolve(path, self.folder)))


def amount(price):
    return int(str(price).replace("RD$", "").replace(",", ""))


def _base(body=True):
    s = Slide(T.BG)
    for center, radius, color, strength in T.BODY_BLOOM if body else T.BLOOM:
        s.light(*center, radius, color, strength)
    return s


def _logo(s):
    mark = Image.open(T.LOGO).convert("RGBA")
    w = T.LOGO_W
    s.layer(mark.resize((w * S, round(w * mark.height / mark.width) * S), Image.LANCZOS), *T.LOGO_XY)


def _foot(s, ctx, swipe=False):
    if swipe:
        w = s.label("Desliza", 64, T.FOOT_Y, mono(26, "b"), T.WHITE, tracking=0.22)
        s.chevrons(64 + w + 22, T.FOOT_Y - 9, 20, T.GREEN)
    s.label(ctx.handle, -64, T.FOOT_Y, mono(26, "m"), T.MUTED, tracking=0.02, align="right", width=W)


def _head(s, text, sub=None):
    """Headline at the top, shrinking to fit three lines. Returns where the visual area can start."""
    y = T.HEAD_TOP
    if text:
        y = s.rich(text, 60, y, 960, lambda z: inter(z, 800), T.HEAD_SIZE, accent=T.GREEN, tracking=-0.035,
                   max_lines=3, min_size=T.HEAD_MIN, leading=1.04)
    if sub:
        y = s.rich(sub, T.MARGIN, y + 8, T.CONTENT_W, lambda z: inter(z, 400), T.BODY_SUB, tracking=-0.02, leading=1.16)
    return y + 30


def _takeaway(s, text):
    """Takeaway on the same bottom baseline on every slide. Returns where the visual area must end."""
    if not text:
        return T.BOXES_BOTTOM
    s.rich(text, T.MARGIN, 0, T.CONTENT_W, lambda z: inter(z, 500), T.TAKEAWAY_SIZE, fill=T.GREEN, tracking=-0.02,
           leading=1.16, max_lines=2, last_baseline=T.TAKEAWAY_BASELINE)
    return s.last_top - 30


def _glass(s, x0, y0, x1, y1):
    s.card((x0, y0, x1, y1), radius=T.GLASS_RADIUS, fill=T.GLASS_FILL, outline=T.GLASS_LINE, width=1.5)


def _fit_label(s, text, x, y, width, size, weight, fill):
    while size > 18 and inter(size, weight).getlength(text) / S > width:
        size -= 1
    s.label(text, x, y, inter(size, weight), fill, tracking=-0.02)


def _boxes(s, steps, bottom):
    """The small step boxes: label over value."""
    n, gap = len(steps), 16
    w = (T.CONTENT_W - gap * (n - 1)) / n
    y = bottom - T.BOX_H
    for i, (label, value) in enumerate(steps):
        x = T.MARGIN + i * (w + gap)
        _glass(s, x, y, x + w, y + T.BOX_H)
        _fit_label(s, label, x + 22, y + 54, w - 44, 29, 500, T.MUTED)
        _fit_label(s, value, x + 22, y + 108, w - 44, 34, 800, T.WHITE)
    return y


def _card_face(image, width, angle=0):
    """A whole card, as a product: never cropped, corners rounded, soft shadow. Returns (image at 2x, padding)."""
    h = round(width * image.height / image.width)
    face = rounded(image.resize((width * S, h * S), Image.LANCZOS), width * 0.045)
    pad = 60 * S
    canvas = Image.new("RGBA", (face.width + 2 * pad, face.height + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new("L", canvas.size, 0)
    shadow.paste(face.getchannel("A").point(lambda v: v * 0.75), (pad, pad + 14 * S))
    canvas.paste((0, 0, 0, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(22 * S)))
    canvas.alpha_composite(face, (pad, pad))
    if angle:
        canvas = canvas.rotate(angle, Image.BICUBIC, expand=True)
    return canvas, pad


def _callout_row(s, y, name, set_name, price, image, variant=None):
    """A listing row pulled out in the green callout border. Returns the callout's bottom."""
    k = (W - 80) * S / T.ROW_CSS_W
    row = ui.listing_row(k, T.ROW_CSS_W, 1, name, set_name, amount(price), image=image, hover=True, last=True,
                         variant=variant)
    h = row.height / S
    s.card((36, y, W - 36, y + h + 8), radius=T.CALLOUT_RADIUS, fill=(10, 10, 10, 255), outline=T.CALLOUT_LINE, width=3)
    s.layer(rounded(row, 16), 40, y + 4)
    return y + h + 8


def _overflow(s, needed, available, what):
    if needed > available:
        s.overflows.append(f"{what} needs {needed:.0f}px, has {available:.0f}px")


def _zone(s, used, top, bottom, what):
    """Check a visual against the zone it was given: too big, or too small to hold the slide."""
    available = bottom - top
    _overflow(s, used, available, what)
    if used / available < T.MIN_FILL:
        s.sparse.append(f"{what} fills {used / available:.0%} of its zone")


def _grow(count, top, bottom, base, largest):
    """Row height that uses the zone, and how much to scale what's inside it."""
    h = (bottom - top - T.GAP * (count - 1)) / count
    h = max(base, min(h, largest))
    return h, h / base


def _fitted(text, size, weight, width):
    while size > 18 and inter(size, weight).getlength(text) / S > width:
        size -= 1
    return size


def _shared_size(s, items, width, room, label_h, size=52, smallest=26):
    """Largest text size at which every item fits its row, wrapped."""
    while size > smallest:
        font = inter(size, 400)
        wrapped = [s._wrap(item, font, width * S, -0.02) for item in items]
        if all(len(lines) * size * 1.14 <= room and max(w for _, w in lines) <= width * S for lines in wrapped):
            break
        size -= 2
    return size


def _big_logo(width):
    """The mark at any size. The PNG is only 282 wide and fades out to the right, so keep its exact outline, sharpen
    it, and paint the mint gradient from BRAND.md fully opaque."""
    mark = Image.open(T.LOGO).convert("RGBA")
    w, h = width * S, round(width * mark.height / mark.width) * S
    grid_y, grid_x = np.mgrid[0:h, 0:w]
    t = np.clip((grid_x / w + (1 - grid_y / h)) / 2, 0, 1)[..., None]  # bottom left to top right
    colour = (1 - t) * np.array(T.LOGO_FROM) + t * np.array(T.LOGO_TO)
    blur = 1.1 * w / mark.width
    soft = mark.getchannel("A").resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))
    alpha = np.clip((np.asarray(soft, dtype=np.float64) - T.LOGO_EDGE) * 14 + 127.5, 0, 255)
    return Image.fromarray(np.uint8(np.dstack([colour, alpha])), "RGBA")


def _logo_hero(s):
    mark = _big_logo(T.COVER_LOGO_W)
    x, y = (W - T.COVER_LOGO_W) / 2, T.COVER_LOGO_Y
    pad = 120 * S
    halo = Image.new("RGBA", (mark.width + 2 * pad, mark.height + 2 * pad), (0, 229, 89, 0))
    tint = Image.new("RGBA", mark.size, (0, 229, 89, 255))
    tint.putalpha(mark.getchannel("A").point(lambda v: v * 0.55))
    halo.alpha_composite(tint, (pad, pad))
    s.layer(halo.filter(ImageFilter.GaussianBlur(50 * S)), x - pad / S, y - pad / S)
    s.layer(mark, x, y)


def hook(slide, ctx):
    hero = slide.get("hero")
    logo_hero = bool(hero) and hero.get("kind") == "logo"
    text_drop = 0
    s = _base(body=logo_hero)  # a smaller corner light on the logo cover, so the mint mark stays readable
    if logo_hero:
        _logo_hero(s)  # the mark is the picture, so no small one in the corner
    else:
        _logo(s)
    if logo_hero:
        pass
    elif hero and hero.get("kind", "listing") == "listing":
        art = ctx.image(hero["card"])
        # A long name wraps and makes the row taller: lift the row and card a little, then move the text down, so the
        # kicker keeps the same gap below the row as with a one-line name.
        k = (W - 80) * S / T.ROW_CSS_W
        row_h = ui.listing_row(k, T.ROW_CSS_W, 1, hero["name"], hero.get("set", ""), amount(hero["price"]), image=art,
                               hover=True, last=True, variant=hero.get("variant")).height / S + 8
        extra = max(0, T.COVER_ROW_Y + row_h + T.COVER_ROW_GAP - T.COVER_TEXT_Y)
        lift = min(extra, 30)
        text_drop = extra - lift
        _callout_row(s, T.COVER_ROW_Y - lift, hero["name"], hero.get("set", ""), hero["price"], art, hero.get("variant"))
        face, pad = _card_face(art, T.COVER_CARD_W, T.COVER_CARD_ANGLE)
        s.layer(face, T.COVER_CARD_X - pad / S, T.COVER_CARD_Y - lift - pad / S)
    elif hero:
        photo = ImageOps.contain(ctx.image(hero["src"]), (T.CONTENT_W * S, 820 * S), Image.LANCZOS)
        s.layer(rounded(photo, 20), (W - photo.width / S) / 2, 60)
    y = T.COVER_TEXT_Y + text_drop if hero else 500
    s.label(slide["kicker"], 66, y, mono(T.COVER_KICKER, "b"), T.GREEN, tracking=0.03)
    bottom = s.rich(slide["head"], 60, y + 18, 960, inter, T.COVER_HEAD, accent=T.GREEN, tracking=-0.04, leading=1.04,
                    max_lines=2 if hero else 4)
    if slide.get("sub"):
        s.rich(slide["sub"], T.MARGIN, bottom + 6, T.CONTENT_W, lambda z: mono(z, "r"), T.COVER_SUB, fill=T.SOFT,
               tracking=-0.01, max_lines=1 if hero else 2)
    _foot(s, ctx, swipe=ctx.total > 1 and not ctx.reel)
    return s


def image(slide, ctx):
    """A full-bleed photo with text on a fade. Own photos only: the lint rejects card art here."""
    s = Slide(T.BG)
    s.layer(rounded(cover(ctx.image(slide["src"]), W, H, tuple(slide.get("focus", (0.5, 0.5)))), 0), 0, 0)
    ramp = np.clip((np.arange(H * S) / (H * S) - 0.45) / 0.35, 0, 1)[:, None]
    alpha = Image.fromarray(np.uint8(np.repeat(ramp, W * S, axis=1) * 245))
    s.im.paste(T.SCRIM, (0, 0), alpha)
    y = 1000
    if slide.get("kicker"):
        s.label(slide["kicker"], 66, y, mono(T.COVER_KICKER, "b"), T.GREEN, tracking=0.03)
    if slide.get("accent"):
        s.rich(slide["accent"], 60, y + 18, 960, lambda z: inter(z, 800), T.HEAD_SIZE, accent=T.GREEN, tracking=-0.035,
               max_lines=2, min_size=T.HEAD_MIN)
    _foot(s, ctx)
    return s


def card(slide, ctx):
    s = _base()
    top = _head(s, slide.get("head"))
    bottom = _takeaway(s, slide.get("foot"))
    art = ctx.image(slide["src"])
    k = (W - 80) * S / T.ROW_CSS_W
    row_h = ui.listing_row(k, T.ROW_CSS_W, 1, slide["name"], slide.get("set", ""), amount(slide["price"]),
                           variant=slide.get("variant")).height / S + 8
    available = bottom - top
    card_h = min(available - row_h + 20, 600)
    _overflow(s, 300 + row_h, available, "card")
    _zone(s, card_h + row_h - 20, top, bottom, "card")
    width = int(card_h * art.width / art.height)
    y = top + (available - card_h - row_h + 20) / 2
    _callout_row(s, y + card_h - 20, slide["name"], slide.get("set", ""), slide["price"], art, slide.get("variant"))
    face, pad = _card_face(art, width)
    s.layer(face, (W - width) / 2 - pad / S, y - pad / S)
    _foot(s, ctx)
    return s


def listing(slide, ctx):
    s = _base()
    top = _head(s, slide.get("head"))
    bottom = _takeaway(s, slide.get("foot"))
    rows = [(r[0], r[1], amount(r[2]), ctx.image(r[3]) if len(r) > 3 and r[3] else None, r[4] if len(r) > 4 else None)
            for r in slide["rows"]]
    k = T.WINDOW_W * S / T.LIST_CSS_W
    frame = window(ui.listing(k, T.LIST_CSS_W, rows, hover=slide.get("hover", 0)), T.WINDOW_W, T.SITE)
    h = frame.height / S
    _zone(s, h, top, bottom, "listing")
    s.layer(frame, 40, top + max((bottom - top - h) / 2, 0))
    _foot(s, ctx)
    return s


def _piece(piece, target_h, ctx):
    name = piece["piece"]
    if name == "whatsapp_chat":
        return ui.whatsapp_chat(T.CONTENT_W, piece["contact"], piece["status"], piece["messages"])
    if name == "offer_modal":
        list_price = amount(piece["list_price"]) if piece.get("list_price") else None
        return ui.offer_modal(860 * S / 448, piece["name"], piece["set"], piece["offer"], list_price)
    art = ctx.image(piece["card"]) if piece.get("card") else None
    if name == "listing_row":
        css_w = 340  # wide enough for a set name like Phantasmal Flames
        row = ui.listing_row(T.CONTENT_W * S / css_w, css_w, 1, piece["name"], piece["set"], amount(piece["price"]), image=art,
                             last=True, variant=piece.get("variant"), own=piece.get("own", False))
        return window(row, T.CONTENT_W, T.SITE)
    if name == "accepted_offer":
        label = ui.WA_SELLER if piece.get("role", "seller") == "seller" else ui.WA_BUYER
        css_w = 88 + 16 + 42 + ui.width_of(label, 12, 700) + 4  # the WhatsApp button on one line; the next one wraps
        return ui.accepted_offer(T.CONTENT_W * S / css_w, css_w, piece["name"], piece["set"], amount(piece["price"]), image=art,
                                 role=piece.get("role", "seller"))
    css_h = {"subir_cartas": 40, "offer_field": 52, "whatsapp": 28, "comprar": 32}[name]
    k = target_h * S / css_h
    if name == "subir_cartas":
        return ui.subir_cartas(k)
    if name == "offer_field":
        return ui.offer_field(k, piece.get("offer", 0), width=piece.get("width", 308))
    if name == "whatsapp":
        label = piece.get("label", ui.WA_SELLER)
        css_w = 42 + ui.width_of(label, 12, 700)  # padding, icon and gap from ui.whatsapp
        return ui.whatsapp(min(k, T.CONTENT_W * S / css_w), label)  # stays inside the slide's margins
    return ui.comprar(k)


def flow(slide, ctx):
    """Real interface pieces, then either the step boxes or a takeaway."""
    s = _base()
    top = _head(s, slide["head"], slide.get("sub"))
    end = _boxes(s, slide["steps"], T.BOXES_BOTTOM) if slide.get("steps") else _takeaway(s, slide.get("foot"))
    pieces = [_piece(p, 160, ctx) for p in slide["pieces"]]
    gap = 28 if slide.get("steps") else 44
    total = sum(p.height / S for p in pieces) + gap * (len(pieces) - 1)
    _zone(s, total, top, end, "flow pieces")
    y = top + max((end - top - total) / 2, 0)
    for piece in pieces:
        _overflow(s, piece.width / S, W - 60, "flow piece width")
        s.layer(piece, (W - piece.width / S) / 2, y)
        y += piece.height / S + gap
    _foot(s, ctx)
    return s


def steps(slide, ctx):
    s = _base()
    top = _head(s, slide.get("head"))
    bottom = _takeaway(s, slide.get("foot"))
    items = slide["steps"]
    h, r = _grow(len(items), top, bottom, 176, 260)
    total = len(items) * h + (len(items) - 1) * T.GAP
    _zone(s, total, top, bottom, "steps")
    y = top + max((bottom - top - total) / 2, 0)
    text_x = T.MARGIN + 130 * r
    text_w = T.MARGIN + T.CONTENT_W - 40 - text_x
    for n, (title, line) in enumerate(items, start=1):
        _glass(s, T.MARGIN, y, T.MARGIN + T.CONTENT_W, y + h)
        s.label(str(n), T.MARGIN + 36, y + h * 0.67, mono(84 * r, "xb"), T.GREEN, tracking=0)
        _fit_label(s, title, text_x, y + h * 0.43, text_w, 50 * r, 800, T.WHITE)
        _fit_label(s, line, text_x, y + h * 0.74, text_w, 36 * r, 400, T.SOFT)
        y += h + T.GAP
    _foot(s, ctx)
    return s


def compare(slide, ctx):
    s = _base()
    top = _head(s, slide.get("head"))
    bottom = _takeaway(s, slide.get("foot"))
    w = (T.CONTENT_W - T.GAP) / 2
    tallest = max(len(slide["left"]["items"]), len(slide["right"]["items"]))
    labels = slide.get("labels")
    h = min(bottom - top, 170 + tallest * (225 if labels else 180))
    _zone(s, h, top, bottom, "compare")
    y0 = top + (bottom - top - h) / 2
    header = 130
    step = (h - header - 30) / tallest
    label_h = 42 if labels else 0
    sides = (slide["left"], slide["right"])
    # One size per slide, so both columns read the same and their rows line up.
    title_size = min(_fitted(side["title"], 60, 800, w - 60) for side in sides)
    size = _shared_size(s, sides[0]["items"] + sides[1]["items"], w - 60, step - label_h - 10, label_h)
    for i, side in enumerate(sides):
        x = T.MARGIN + i * (w + T.GAP)
        _glass(s, x, y0, x + w, y0 + h)
        s.label(side["title"], x + 30, y0 + 88, inter(title_size, 800), T.GREEN if i else T.WHITE, tracking=-0.02)
        y = y0 + header
        for row, item in enumerate(side["items"]):
            if labels:
                s.label(labels[row].upper(), x + 30, y + 24, mono(22, "b"), T.MUTED, tracking=0.16)
            end = s.rich(item, x + 30, y + label_h, w - 60, lambda z: inter(z, 400), size, fill=T.SOFT, tracking=-0.02,
                         leading=1.14, max_lines=6, min_size=size)
            _overflow(s, end, y + step + 2, "compare item")
            y += step
    _foot(s, ctx)
    return s


def rows(slide, ctx):
    s = _base()
    top = _head(s, slide.get("head"))
    bottom = _takeaway(s, slide.get("foot"))
    items = slide["rows"]
    h, r = _grow(len(items), top, bottom, 146, 260)
    total = len(items) * h + (len(items) - 1) * T.GAP
    _zone(s, total, top, bottom, "rows")
    y = top + max((bottom - top - total) / 2, 0)
    for label, value in items:
        _glass(s, T.MARGIN, y, T.MARGIN + T.CONTENT_W, y + h)
        _fit_label(s, label, T.MARGIN + 36, y + h * 0.40, T.CONTENT_W - 72, 30 * r, 500, T.MUTED)
        _fit_label(s, value, T.MARGIN + 36, y + h * 0.79, T.CONTENT_W - 72, 46 * r, 800, T.WHITE)
        y += h + T.GAP
    _foot(s, ctx)
    return s


def recap(slide, ctx):
    s = _base()
    top = _head(s, slide.get("head"))
    bottom = _takeaway(s, slide.get("foot"))
    items = slide["items"]
    h, r = _grow(len(items), top, bottom, 108, 220)
    total = len(items) * h + (len(items) - 1) * T.GAP
    _zone(s, total, top, bottom, "recap")
    y = top + max((bottom - top - total) / 2, 0)
    pad = h * 0.36
    size = min(_fitted(item, 42 * r, 700, T.CONTENT_W - 2 * pad) for item in items)  # one size for every pill
    for item in items:
        w = inter(size, 700).getlength(item) / S + 2 * pad
        s.card((T.MARGIN, y, T.MARGIN + w, y + h), radius=h / 2, fill=T.GLASS_FILL, outline=T.GLASS_LINE, width=1.5)
        s.label(item, T.MARGIN + pad, y + h / 2 + size * 0.36, inter(size, 700), T.WHITE, tracking=-0.02)
        y += h + T.GAP
    _foot(s, ctx)
    return s


def statement(slide, ctx):
    s = _base()
    _logo(s)
    bottom = s.rich(slide["head"], 60, 470, 960, inter, 128, accent=T.GREEN, align="center", tracking=-0.04, leading=1.04,
                    max_lines=3, min_size=72)
    if slide.get("sub"):
        font = mono(40, "b")
        w = font.getlength(slide["sub"]) / S + 88
        y = bottom + 50
        s.card(((W - w) / 2, y, (W + w) / 2, y + 96), radius=16, fill=T.GREEN)
        s.label(slide["sub"], 0, y + 62, font, "#000000", tracking=0, align="center", width=W)
    _foot(s, ctx)
    return s


RENDERERS = {"hook": hook, "image": image, "card": card, "listing": listing, "flow": flow, "steps": steps,
             "compare": compare, "rows": rows, "recap": recap, "statement": statement}


def render_slide(slide, ctx):
    return RENDERERS[slide["type"]](slide, ctx)
