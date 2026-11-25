"""Drawing primitives for Tcg.rd carousels. Every coordinate is in final 1080x1350 pixels."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT.parent / "marca" / "fonts"
W, H, S = 1080, 1350, 2  # draw at 2x, downsample once in Slide.save

_MONO = {"r": "Regular", "m": "Medium", "b": "Bold", "xb": "ExtraBold"}
_noise = None


def _font_file(name):
    for folder in (FONTS, ROOT / "assets" / "fonts"):
        if (folder / name).exists():
            return folder / name
    return None


def mono(size, weight="b"):
    path = _font_file(f"JetBrainsMono-{_MONO[weight]}.ttf")
    return ImageFont.truetype(str(path), round(size * S)) if path else ImageFont.load_default(round(size * S))


def inter(size, weight=900):
    path = _font_file("Inter[opsz,wght].ttf")
    if not path:
        return mono(size, "xb" if weight >= 800 else "b" if weight >= 600 else "r")  # missing face: fall back
    font = ImageFont.truetype(str(path), round(size * S))
    font.set_variation_by_axes([32, weight])
    return font


def rgb(value):
    if isinstance(value, str):
        value = value.lstrip("#")
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(value)


def _advance(text, font, tracking):
    return font.getlength(text) + tracking * font.size * max(len(text) - 1, 0)


def _text_mask(size, placements):
    """White-on-black mask of (x, baseline, text, font, tracking) placements, in 2x pixels."""
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for x, y, text, font, tracking in placements:
        _draw_tracked(draw, x, y, text, font, 255, tracking)
    return mask


def _draw_tracked(draw, x, y, text, font, fill, tracking):
    # Pillow has no letter-spacing. Prefix lengths keep the font's kerning.
    for i, char in enumerate(text):
        offset = font.getlength(text[:i + 1]) - font.getlength(char) + tracking * font.size * i
        draw.text((x + offset, y), char, font=font, fill=fill, anchor="ls")


class Slide:
    def __init__(self, bg="#0a0a0a"):
        self.im = Image.new("RGB", (W * S, H * S), rgb(bg))
        self.grain_sigma = 0
        self.overflows = []
        self.sparse = []
        self.last_top = 0

    @property
    def draw(self):
        return ImageDraw.Draw(self.im, "RGBA")

    def light(self, cx, cy, radius, color, strength=1.0):
        """Soft radial light, screen-blended. Computed small and upscaled: it has no detail."""
        w, h = W // 4, H // 4
        y, x = np.mgrid[0:h, 0:w] * 4.0
        falloff = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / radius ** 2) * strength
        layer = Image.fromarray(np.uint8(np.clip(falloff, 0, 1) * 255)).resize(self.im.size, Image.BICUBIC)
        f = np.asarray(layer, dtype=np.float32)[..., None] / 255
        base = np.asarray(self.im, dtype=np.float32) / 255
        c = np.array(rgb(color), dtype=np.float32) / 255
        self.im = Image.fromarray(np.uint8(np.clip(1 - (1 - base) * (1 - c * f), 0, 1) * 255))

    def grid(self, step, color, alpha):
        d = self.draw
        for x in range(0, W + 1, step):
            d.line([(x * S, 0), (x * S, H * S)], fill=(*rgb(color), alpha), width=S)
        for y in range(0, H + 1, step):
            d.line([(0, y * S), (W * S, y * S)], fill=(*rgb(color), alpha), width=S)

    def rich(self, text, x, y, width, font, size, fill="#ffffff", accent=None, align="left", tracking=-0.02,
             leading=1.08, max_lines=3, min_size=30, pill=None, glow=None, last_baseline=None):
        """Wrapped text with *accent* words and explicit \\n. Shrinks to fit. Returns the bottom y.
        last_baseline pins the last line instead of the top; last_top then says where the block starts."""
        accent = accent or fill
        while True:
            f = font(size)
            lines = self._wrap(text, f, width * S, tracking)
            widest = max(sum_width for _, sum_width in lines)
            fits = len(lines) <= max_lines and widest <= width * S
            if fits or size <= min_size:
                break
            size -= 2
        if not fits:
            self.overflows.append(f"text doesn't fit: {text[:40]}")
        gap = _advance(" ", f, 0)
        line_h = size * leading * S
        baseline = y * S + size * 0.86 * S
        if last_baseline is not None:
            baseline = last_baseline * S - (len(lines) - 1) * line_h
        self.last_top = baseline / S - size * 0.86
        placed = []
        for words, line_w in lines:
            cx = x * S
            if align == "center":
                cx += (width * S - line_w) / 2
            elif align == "right":
                cx += width * S - line_w
            for word, is_accent in words:
                placed.append((cx, baseline, word, is_accent))
                cx += _advance(word, f, tracking) + gap
            baseline += line_h
        if pill:
            d = self.draw
            pad = 0.16 * size * S
            for cx, base, word, is_accent in placed:
                if is_accent:
                    box = [cx - pad, base - size * 0.84 * S, cx + _advance(word, f, tracking) + pad, base + size * 0.2 * S]
                    d.rounded_rectangle(box, radius=size * 0.16 * S, fill=rgb(pill))
        if glow:
            self._glow([(p[0], p[1], p[2], f, tracking) for p in placed if p[3] or glow.get("all")], glow)
        d = self.draw
        for cx, base, word, is_accent in placed:
            _draw_tracked(d, cx, base, word, f, rgb(accent if is_accent else fill), tracking)
        return (baseline - line_h) / S + size * 0.3

    def _wrap(self, text, font, width, tracking):
        gap = _advance(" ", font, 0)
        lines = []
        for paragraph in text.split("\n"):
            current, current_w, active = [], 0, False
            for raw in paragraph.split(" "):
                is_accent = active or raw.startswith("*")
                if raw.startswith("*"):
                    active = True
                if raw.endswith("*"):
                    active = False
                word = raw.strip("*")
                w = _advance(word, font, tracking)
                if current and current_w + gap + w > width:
                    lines.append((current, current_w))
                    current, current_w = [], 0
                current_w += (gap if current else 0) + w
                current.append((word, is_accent))
            lines.append((current, current_w))
        return lines

    def _glow(self, placements, glow):
        # Pad-free: the mask is the whole canvas, so a blur never clips into a rectangle.
        mask = _text_mask(self.im.size, placements)
        for radius, alpha in glow["layers"]:
            blurred = mask.filter(ImageFilter.GaussianBlur(radius * S)).point(lambda v: v * alpha)
            self.im.paste(rgb(glow["color"]), (0, 0), blurred)

    def label(self, text, x, y, font, fill, tracking=0.12, align="left", width=0):
        f = font
        w = _advance(text, f, tracking) / S
        if align == "center":
            x += (width - w) / 2
        elif align == "right":
            x += width - w
        _draw_tracked(self.draw, x * S, y * S, text, f, rgb(fill), tracking)
        return w

    def glitch(self, text, x, y, font, fill="#ffffff", red="#ff2b6d", cyan="#00e5ff", offset=2.5, tracking=-0.03):
        d = self.draw
        _draw_tracked(d, (x - offset) * S, y * S, text, font, rgb(red), tracking)
        _draw_tracked(d, (x + offset) * S, y * S, text, font, rgb(cyan), tracking)
        _draw_tracked(d, x * S, y * S, text, font, rgb(fill), tracking)

    def card(self, box, radius=24, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        self.draw.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=radius * S, fill=fill,
                                    outline=outline, width=round(width * S))

    def layer(self, image, x, y, opacity=1.0):
        """Paste an RGBA image already at 2x scale."""
        image = image.convert("RGBA")
        alpha = image.getchannel("A")
        if opacity < 1:
            alpha = alpha.point(lambda v: v * opacity)
        self.im.paste(image.convert("RGB"), (round(x * S), round(y * S)), alpha)

    def chevrons(self, x, y, size, color, count=3):
        d = self.draw
        for i in range(count):
            left = (x + i * size * 0.9) * S
            d.polygon([(left, (y - size / 2) * S), (left + size * S, y * S), (left, (y + size / 2) * S)],
                      fill=(*rgb(color), 255 - (count - 1 - i) * 70))

    def save(self, path):
        out = self.im.resize((W, H), Image.LANCZOS)
        if self.grain_sigma:
            out = Image.fromarray(np.uint8(np.clip(np.asarray(out, dtype=np.float32) + _grain() * self.grain_sigma, 0, 255)))
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        out.save(path)
        return out


def _grain():
    # One noise field per process, so --only N renders stay identical.
    global _noise
    if _noise is None:
        _noise = np.random.default_rng(1350).normal(0, 1, (H, W, 1)).astype(np.float32)
    return _noise


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def cover(image, w, h, focus=(0.5, 0.5)):
    """Scale and crop to w x h final pixels (returned at 2x)."""
    return ImageOps.fit(image, (w * S, h * S), Image.LANCZOS, centering=focus)


def rounded(image, radius, outline=None, width=0):
    """RGBA copy with rounded corners. Radius and width in final pixels."""
    out = image.convert("RGBA")
    mask = Image.new("L", out.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, out.width - 1, out.height - 1], radius=radius * S, fill=255)
    out.putalpha(mask)
    if outline:
        ImageDraw.Draw(out, "RGBA").rounded_rectangle([0, 0, out.width - 1, out.height - 1], radius=radius * S,
                                                      outline=outline, width=round(width * S))
    return out


def cutout_white(image, threshold=26, feather=1.2):
    """Remove a plain white backdrop by flooding in from the corners."""
    marked = image.convert("RGB").copy()
    key = (255, 0, 255)
    for xy in [(0, 0), (marked.width - 1, 0), (0, marked.height - 1), (marked.width - 1, marked.height - 1)]:
        ImageDraw.floodfill(marked, xy, key, thresh=threshold)
    arr = np.asarray(marked)
    alpha = Image.fromarray(np.uint8(~np.all(arr == key, axis=2)) * 255)
    alpha = alpha.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(feather))  # shave the white halo
    out = image.convert("RGBA")
    out.putalpha(alpha)
    return out


def window(content, w, url, radius=22, bar=54, bar_fill=(22, 24, 23), border=(255, 255, 255, 46)):
    """Browser-style frame around a real capture. w and sizes in final pixels, returned at 2x."""
    scale = w * S / content.width
    h = round(content.height * scale) + bar * S
    frame = Image.new("RGB", (w * S, h), bar_fill)
    frame.paste(content.resize((w * S, h - bar * S), Image.LANCZOS), (0, bar * S))
    d = ImageDraw.Draw(frame, "RGBA")
    for i, color in enumerate(["#ff2b6d", "#ffffff", "#00e559"]):
        cx, cy = (30 + i * 26) * S, bar * S // 2
        fill = (*rgb(color), 200 if i != 1 else 70)
        d.ellipse([cx - 7 * S, cy - 7 * S, cx + 7 * S, cy + 7 * S], fill=fill)
    d.text((w * S // 2, bar * S // 2), url, font=mono(20, "m"), fill=(255, 255, 255, 150), anchor="mm")
    return rounded(frame, radius, outline=border, width=1.5)


def fade(image, start, end):
    """Fade an RGBA image to transparent between two heights (0 to 1). Multiplies, never replaces, alpha."""
    arr = np.asarray(image.convert("RGBA")).copy()
    h = arr.shape[0]
    ramp = np.clip((end * h - np.arange(h)) / max((end - start) * h, 1), 0, 1)[:, None]
    arr[..., 3] = np.uint8(arr[..., 3] * ramp)
    return Image.fromarray(arr, "RGBA")


def perspective(image, quad):
    """Warp an RGBA image onto quad (TL, TR, BR, BL in final pixels). Returns a full 2x canvas layer."""
    w, h = image.size
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    rows, rhs = [], []
    for (dx, dy), (sx, sy) in zip([(x * S, y * S) for x, y in quad], src):
        rows.append([dx, dy, 1, 0, 0, 0, -sx * dx, -sx * dy])
        rows.append([0, 0, 0, dx, dy, 1, -sy * dx, -sy * dy])
        rhs += [sx, sy]
    coeffs = np.linalg.solve(np.array(rows, dtype=float), np.array(rhs, dtype=float))
    return image.convert("RGBA").transform((W * S, H * S), Image.PERSPECTIVE, tuple(coeffs), Image.BICUBIC)
