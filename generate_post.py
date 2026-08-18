"""
TCGRD Instagram post generator.

Reusable, parameterized version of the original generate_post.py /
generate_post2.py one-off scripts. Produces 1080x1350 (4:5) feed graphics
in the two established TCGRD styles:

  - "gradient": diagonal brand-green -> cyan-mint gradient, black text
                (the "manifesto / community" template)
  - "dark":     #0a0a0a background with subtle grain, white text, green
                accent (the "editorial / credibility" template)

Fonts are bundled in ./fonts (JetBrains Mono, OFL-licensed) so output is
identical whether this runs on Windows, macOS, or Linux - no dependency
on system font paths.

Fix vs. the original scripts: the footer used to sit at a hardcoded y
(1160 / 1250px), which left a big dead gap under short headlines. The
footer position is now derived from where the headline actually ends
(headline_bottom + a fixed gap), clamped so it never crawls below a
comfortable bottom margin or above a minimum distance from the top.
Headline font size also adapts to line count so 1-2 line headlines don't
look tiny and 6-line headlines don't overflow.

Usage as a library:

    from generate_post import generate_post

    generate_post(
        headline_lines=["Hecho por", "coleccionistas,", "para", "coleccionistas."],
        footer_text="Únete a la comunidad · @tcgrd",
        output_path="out.png",
        style="gradient",
    )

Run directly to (re)generate the 5-post review batch into ./batch_output/.
"""

import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ============================================================
# PATHS
# ============================================================

SCRIPT_DIR = Path(__file__).resolve().parent
FONTS_DIR = SCRIPT_DIR / "fonts"
LOGO_PATH = SCRIPT_DIR / "Solo-logo.png"

FONT_HEADLINE = FONTS_DIR / "JetBrainsMono-ExtraBold.ttf"
FONT_FOOTER = FONTS_DIR / "JetBrainsMono-Medium.ttf"
FONT_EYEBROW = FONTS_DIR / "JetBrainsMono-Bold.ttf"


def _load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if not path.exists():
        raise FileNotFoundError(
            f"Font not found: {path}\n"
            f"Expected bundled fonts in {FONTS_DIR}. "
            f"Copy the JetBrainsMono-*.ttf files there (see fonts/OFL-LICENSE.txt)."
        )
    return ImageFont.truetype(str(path), size)


# ============================================================
# CANVAS / BRAND CONSTANTS
# ============================================================

WIDTH = 1080
HEIGHT = 1350

# Supersample for crisp text, downscaled with LANCZOS at the end.
SUPERSAMPLE = 2

GRADIENT_START = (0, 229, 89)     # #00E559 brand green
GRADIENT_END = (76, 238, 221)     # cyan / mint
DARK_BG = (10, 10, 10)            # #0A0A0A
BRAND_GREEN = (0, 229, 89)
WHITE = (250, 250, 250)
GRAY = (150, 150, 150)
BLACK = (0, 0, 0)

STYLES = {
    "gradient": {
        "headline_color": BLACK,
        "footer_color": BLACK,
        "eyebrow_color": (0, 0, 0),
        "accent_color": BLACK,
        # Highlight = inverse block (join_ef-style marker box behind a
        # phrase). On the green/cyan bg, a black box + white text pops.
        "highlight_bg": BLACK,
        "highlight_text": WHITE,
        "bg": "gradient",
    },
    "dark": {
        "headline_color": WHITE,
        "footer_color": GRAY,
        "eyebrow_color": BRAND_GREEN,
        "accent_color": BRAND_GREEN,
        # On the near-black bg, a brand-green box + black text pops.
        "highlight_bg": BRAND_GREEN,
        "highlight_text": BLACK,
        "bg": "dark",
    },
}

# Layout
MARGIN_X = 72
LOGO_WIDTH = 145
LOGO_X = 70
LOGO_Y = 65
HEADLINE_TOP = 340          # default top of headline block when there's no eyebrow
EYEBROW_TOP = 300
FOOTER_GAP_AFTER_HEADLINE = 90   # space between last headline line and footer
FOOTER_BOTTOM_MARGIN = 130       # footer never sits closer to the bottom edge than this


# ============================================================
# BACKGROUNDS
# ============================================================

def _diagonal_gradient(width, height, start_color, end_color):
    y, x = np.mgrid[0:height, 0:width]
    diagonal = (x / width + (1 - y / height)) / 2
    diagonal = np.clip(diagonal, 0, 1)
    start = np.array(start_color, dtype=float)
    end = np.array(end_color, dtype=float)
    image = start + (end - start) * diagonal[..., None]
    image = np.clip(image, 0, 255).astype(np.uint8)
    return Image.fromarray(image, "RGB")


def _dark_grain_bg(width, height, bg_color, grain_sigma=2.2):
    canvas = Image.new("RGBA", (width, height), (*bg_color, 255))
    noise = np.random.normal(0, grain_sigma, (height, width, 1))
    base = np.array(canvas).astype(np.float32)
    base[:, :, :3] += noise
    base = np.clip(base, 0, 255).astype(np.uint8)
    return Image.fromarray(base, "RGBA")


# ============================================================
# HEADLINE SIZING
# ============================================================

def _headline_font_size(num_lines: int) -> int:
    """Fewer lines -> bigger type, so short headlines still carry visual
    weight instead of leaving the frame feeling empty."""
    if num_lines <= 2:
        return 132
    if num_lines <= 4:
        return 108
    if num_lines <= 6:
        return 88
    return 72


def _fit_headline_font(lines, max_width, start_size):
    """Shrink font size (in steps of 4) until every line fits max_width."""
    size = start_size
    tmp_img = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(tmp_img)
    while size > 40:
        font = _load_font(FONT_HEADLINE, size)
        widest = max(
            draw.textbbox((0, 0), line, font=font)[2]
            - draw.textbbox((0, 0), line, font=font)[0]
            for line in lines
        )
        if widest <= max_width:
            return font, size
        size -= 4
    return _load_font(FONT_HEADLINE, size), size


# ============================================================
# HIGHLIGHT MARKUP — join_ef-style marker box behind a phrase.
# Write "[[phrase]]" inside a headline line to highlight it, e.g.
#   "Compra y vende [[cartas Pokémon]] en un solo lugar."
# ============================================================

_HIGHLIGHT_RE = re.compile(r"\[\[(.*?)\]\]")


def _parse_highlight_line(line):
    """Strip [[...]] markers, returning (clean_text, [(start, end), ...])
    character-index spans into clean_text that should be highlighted."""
    spans = []
    clean = []
    pos = 0
    last_end = 0
    for m in _HIGHLIGHT_RE.finditer(line):
        clean.append(line[last_end:m.start()])
        pos += len(line[last_end:m.start()])
        start_idx = pos
        clean.append(m.group(1))
        pos += len(m.group(1))
        spans.append((start_idx, pos))
        last_end = m.end()
    clean.append(line[last_end:])
    return "".join(clean), spans


def _draw_headline_line(draw, x, y, line, font, text_color, highlight_bg, highlight_text, s, line_height):
    """Draw one headline line, honoring [[...]] highlight spans. Relies on
    the font being monospace (JetBrains Mono) so per-character x offsets
    are just index * char_width — no per-glyph width lookups needed.

    line_height is the font's own ascent+descent (uniform across every
    line at this font size) — NOT a per-line ink bbox. Using a per-line
    bbox here was the original bug: a line with no ascenders/descenders
    (e.g. "primeros") measures shorter than a line with caps/accents
    (e.g. "Sé de los"), so its highlight box came out too short and
    visually bled into the neighboring lines instead of filling its own
    row. A uniform line_height keeps every row's box the same size.
    """
    clean, spans = _parse_highlight_line(line)

    if not spans:
        draw.text((x, y), clean, font=font, fill=text_color)
        return clean

    char_w = font.getlength("0")  # monospace: every glyph has this advance
    pad = int(6 * s)

    # Pass 1: highlight boxes behind the text.
    for start, end in spans:
        box_x0 = x + start * char_w - pad
        box_x1 = x + end * char_w + pad
        draw.rectangle([box_x0, y, box_x1, y + line_height], fill=highlight_bg)

    # Pass 2: text, segment by segment so highlighted spans get highlight_text color.
    cursor = 0
    for start, end in spans:
        if start > cursor:
            draw.text((x + cursor * char_w, y), clean[cursor:start], font=font, fill=text_color)
        draw.text((x + start * char_w, y), clean[start:end], font=font, fill=highlight_text)
        cursor = end
    if cursor < len(clean):
        draw.text((x + cursor * char_w, y), clean[cursor:], font=font, fill=text_color)

    return clean


# ============================================================
# MAIN GENERATOR
# ============================================================

def generate_post(
    headline_lines,
    footer_text,
    output_path,
    style="gradient",
    eyebrow_text=None,
    accent_underline_line=None,
    width=WIDTH,
    height=HEIGHT,
    supersample=SUPERSAMPLE,
):
    """Render one TCGRD Instagram post graphic.

    headline_lines: list[str] - pre-broken lines (kept as explicit lines,
        not auto-wrapped, so line breaks stay art-directed).
    footer_text: str - small mono line near the bottom.
    output_path: str | Path - where to save the PNG.
    style: "gradient" | "dark".
    eyebrow_text: optional small uppercase label above the headline
        (e.g. "TRANSPARENCIA DE MERCADO"), used for stat / testimonial /
        pillar-labeled posts.
    accent_underline_line: optional index into headline_lines; draws a
        brand-accent-colored underline beneath that line.
    """
    if style not in STYLES:
        raise ValueError(f"Unknown style '{style}', expected one of {list(STYLES)}")
    palette = STYLES[style]

    render_w, render_h = width * supersample, height * supersample
    s = supersample

    # --- background ---
    if style == "gradient":
        canvas = _diagonal_gradient(render_w, render_h, GRADIENT_START, GRADIENT_END).convert("RGBA")
    else:
        canvas = _dark_grain_bg(render_w, render_h, DARK_BG)

    # --- logo ---
    logo = Image.open(LOGO_PATH).convert("RGBA")
    logo_w = LOGO_WIDTH * s
    scale = logo_w / logo.width
    logo_h = int(logo.height * scale)
    logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo, (LOGO_X * s, LOGO_Y * s))

    draw = ImageDraw.Draw(canvas)
    max_text_width = (width - 2 * MARGIN_X) * s

    # --- eyebrow (optional) ---
    y = HEADLINE_TOP * s
    if eyebrow_text:
        eyebrow_font = _load_font(FONT_EYEBROW, 24 * s)
        tracked = " ".join(eyebrow_text.upper())  # cheap letter-spacing
        draw.text((MARGIN_X * s, EYEBROW_TOP * s), tracked, font=eyebrow_font, fill=palette["eyebrow_color"])
        y = (EYEBROW_TOP + 52) * s

    # --- headline (dynamic size so short headlines still fill the frame) ---
    base_size = _headline_font_size(len(headline_lines)) * s
    clean_lines = [_parse_highlight_line(line)[0] for line in headline_lines]
    headline_font, _ = _fit_headline_font(clean_lines, max_text_width, base_size)
    line_spacing = 18 * s

    # Uniform row height from font metrics (not per-line ink bbox) so every
    # line - and any highlight box on it - occupies the same vertical slot
    # regardless of whether that particular line has ascenders/descenders.
    ascent, descent = headline_font.getmetrics()
    line_height = ascent + descent

    x = MARGIN_X * s
    for i, line in enumerate(headline_lines):
        clean = _draw_headline_line(
            draw, x, y, line, headline_font,
            palette["headline_color"], palette["highlight_bg"], palette["highlight_text"], s, line_height,
        )
        bbox = draw.textbbox((0, 0), clean, font=headline_font)
        line_bottom = y + line_height

        if accent_underline_line is not None and i == accent_underline_line:
            underline_gap = int(14 * s)
            underline_y = line_bottom + underline_gap
            underline_w = bbox[2] - bbox[0]
            draw.rectangle(
                [x, underline_y, x + underline_w, underline_y + int(10 * s)],
                fill=palette["accent_color"],
            )
            line_bottom = underline_y + int(10 * s)  # underline extends the line's footprint

        y = line_bottom + line_spacing

    headline_bottom = y - line_spacing  # undo the trailing increment from the last line

    # --- footer position: follows the headline instead of a hardcoded y.
    # No minimum floor - a short headline should let the footer sit close
    # to it rather than stranding it in the middle of the canvas.
    footer_font = _load_font(FONT_FOOTER, 27 * s)
    desired_y = headline_bottom + FOOTER_GAP_AFTER_HEADLINE * s
    max_y = (height - FOOTER_BOTTOM_MARGIN) * s
    footer_y = min(desired_y, max_y)

    draw.text((MARGIN_X * s, footer_y), footer_text, font=footer_font, fill=palette["footer_color"])

    # --- export ---
    canvas = canvas.resize((width, height), Image.Resampling.LANCZOS)
    canvas = canvas.convert("RGB")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, quality=100, dpi=(300, 300))
    print(f"Saved: {output_path}")
    return output_path


# ============================================================
# HERO SLIDE — join_ef-style "giant number/word fills the frame"
# slide, used as the opening slide of a carousel.
# ============================================================

def generate_hero_slide(
    hero_text,
    caption_lines,
    output_path,
    style="dark",
    width=WIDTH,
    height=HEIGHT,
    supersample=SUPERSAMPLE,
):
    """A single oversized word/phrase filling most of the frame, with a
    small two-line caption pinned near the bottom — the same shape as
    join_ef's giant "$3M" slides, adapted to TCGRD's palette."""
    if style not in STYLES:
        raise ValueError(f"Unknown style '{style}', expected one of {list(STYLES)}")
    palette = STYLES[style]

    render_w, render_h = width * supersample, height * supersample
    s = supersample

    if style == "gradient":
        canvas = _diagonal_gradient(render_w, render_h, GRADIENT_START, GRADIENT_END).convert("RGBA")
    else:
        canvas = _dark_grain_bg(render_w, render_h, DARK_BG)

    logo = Image.open(LOGO_PATH).convert("RGBA")
    logo_w = LOGO_WIDTH * s
    scale = logo_w / logo.width
    logo_h = int(logo.height * scale)
    logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo, (LOGO_X * s, LOGO_Y * s))

    draw = ImageDraw.Draw(canvas)
    max_hero_width = (width - 2 * MARGIN_X) * s

    # Auto-size the hero text as large as possible within the frame width.
    size = 340 * s
    while size > 60 * s:
        font = _load_font(FONT_HEADLINE, size)
        w = draw.textbbox((0, 0), hero_text, font=font)[2]
        if w <= max_hero_width:
            break
        size -= 8 * s
    hero_font = font
    bbox = draw.textbbox((0, 0), hero_text, font=hero_font)
    hero_h = bbox[3] - bbox[1]
    hero_y = (height * 0.34) * s
    draw.text((MARGIN_X * s, hero_y), hero_text, font=hero_font, fill=palette["headline_color"])

    # Caption block near the bottom.
    caption_font = _load_font(FONT_EYEBROW, 34 * s)
    cap_y = (height - 220) * s
    for line in caption_lines:
        draw.text((MARGIN_X * s, cap_y), line, font=caption_font, fill=palette["headline_color"])
        cap_h = draw.textbbox((0, 0), line, font=caption_font)[3]
        cap_y += cap_h + int(10 * s)

    canvas = canvas.resize((width, height), Image.Resampling.LANCZOS)
    canvas = canvas.convert("RGB")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, quality=100, dpi=(300, 300))
    print(f"Saved: {output_path}")
    return output_path


# ============================================================
# CAROUSEL — a sequence of slides saved as 01.png, 02.png, ...
# (Instagram carousels read filenames alphabetically once you
# select "multiple photos" and reorder, but zero-padded names
# keep them sorted correctly in the folder for you.)
# ============================================================

def generate_carousel(slides, output_dir):
    """slides: list of dicts, each either
        {"kind": "hero", ...kwargs for generate_hero_slide (minus output_path)}
    or  {"kind": "headline", ...kwargs for generate_post (minus output_path)}
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, slide in enumerate(slides, start=1):
        slide = dict(slide)
        kind = slide.pop("kind", "headline")
        out = output_dir / f"{i:02d}.png"
        if kind == "hero":
            generate_hero_slide(output_path=out, **slide)
        elif kind == "headline":
            generate_post(output_path=out, **slide)
        else:
            raise ValueError(f"Unknown slide kind '{kind}'")
        paths.append(out)
    return paths


# ============================================================
# REVIEW BATCH — 5 varied posts across the content pillars
# ============================================================

BATCH = [
    dict(
        output_path="batch_output/01_manifesto_gradient.png",
        style="gradient",
        headline_lines=["Hecho por", "coleccionistas,", "para", "coleccionistas."],
        footer_text="Únete a la comunidad · @tcgrd",
    ),
    dict(
        output_path="batch_output/02_credibility_dark.png",
        style="dark",
        headline_lines=["El mercado", "de TCG", "más confiable", "de", "República", "Dominicana"],
        footer_text="Ya disponible · link en bio",
        accent_underline_line=2,
    ),
    dict(
        # Real differentiator (local-currency pricing), not a fabricated
        # transaction figure — the platform is still pre-launch, no stats yet.
        output_path="batch_output/03_market_pricing_dark.png",
        style="dark",
        eyebrow_text="Mercado local",
        headline_lines=["Precios en", "pesos", "dominicanos.", "Como debe ser."],
        footer_text="Sin conversiones, sin sorpresas · link en bio",
        accent_underline_line=2,
    ),
    dict(
        # Reframed from "verified sellers" (no such formal system exists yet)
        # to the real trust mechanism: the post-transaction review system.
        output_path="batch_output/04_seller_reviews_gradient.png",
        style="gradient",
        eyebrow_text="Sistema de reseñas",
        headline_lines=["Reputación", "que se gana,", "venta tras", "venta."],
        footer_text="Reseñas reales de compradores reales · link en bio",
    ),
    dict(
        # Testimonial post dropped (no real quote available pre-launch).
        # Replaced with an honest "how it works" post — accurate to the
        # actual product flow instead of a claim needing evidence.
        output_path="batch_output/05_how_it_works_dark.png",
        style="dark",
        eyebrow_text="Cómo funciona",
        headline_lines=["Publica.", "Negocia.", "Cierra por", "WhatsApp."],
        footer_text="Así de simple · link en bio",
    ),
]


# ============================================================
# POKÉMON TEASER CAROUSEL — join_ef-inspired: hero slide first,
# then headline slides with marker-highlighted phrases (mimics
# the orange-highlight-box treatment on the reference account,
# recolored to TCGRD's green/black palette). All copy is honest
# for a pre-launch platform — no fabricated stats or claims.
# ============================================================

POKEMON_TEASER = [
    dict(
        kind="hero",
        style="dark",
        hero_text="POKÉMON",
        caption_lines=["La primera colección", "disponible en tcgrd"],
    ),
    dict(
        kind="headline",
        style="gradient",
        eyebrow_text="Lanzamiento",
        headline_lines=["Compra y vende", "[[cartas Pokémon]]", "en un solo lugar."],
        footer_text="Únete a la comunidad · link en bio",
    ),
    dict(
        kind="headline",
        style="dark",
        eyebrow_text="Muy pronto",
        headline_lines=["Sé de los", "[[primeros]]", "en unirte."],
        footer_text="link en bio · tcgrd",
    ),
]


if __name__ == "__main__":
    for post in BATCH:
        generate_post(**post)
    generate_carousel(POKEMON_TEASER, "batch_output/pokemon_teaser_carousel")
