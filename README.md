# TCGRD content generator

`generate_post.py` is the reusable Instagram post generator for TCGRD. It
replaces the old one-off `generate_post.py` / `generate_post2.py` scripts.

## What changed from the old scripts

- **One function, not two scripts.** `generate_post(...)` takes headline
  lines, footer text, and a `style` ("gradient" or "dark") and produces a
  1080x1350 PNG. Both old templates are style presets inside it.
- **Fixed the spacing bug.** The old scripts pinned the footer to a
  hardcoded y (1160px / 1250px), which left a big dead gap under short
  headlines. The footer position is now derived from where the headline
  actually ends (`headline_bottom + 90px`), so it always sits close to the
  text. It's still clamped to a minimum bottom margin so it never runs off
  the canvas on long headlines.
- **Headline size adapts to line count** (1-2 lines render bigger, 5+ lines
  render smaller) so short headlines still carry visual weight instead of
  looking lost, and an auto-shrink pass keeps any single long line from
  overflowing the canvas width.
- **Fonts are bundled**, not referenced from `C:/Windows/Fonts/...`. See
  below — this means the script now runs identically on Windows, macOS, or
  Linux, and the visuals switched from Arial/Consolas placeholders to
  JetBrains Mono, matching the site's actual brand typography.
- **New optional `eyebrow_text` param** — a small tracked-letter label above
  the headline (e.g. "TRANSPARENCIA DE MERCADO"), useful for stat/testimonial/
  pillar-labeled posts.
- **New optional `accent_underline_line` param** — draws a brand-green
  underline beneath a specific headline line (used for the "confiable" /
  stat-callout treatment).

## Fonts

`fonts/` contains JetBrains Mono (OFL-licensed, see `fonts/OFL-LICENSE.txt`):
ExtraBold (headlines), Bold (eyebrow labels), Medium (footer). These are
committed alongside the script so generation doesn't depend on what's
installed system-wide on whichever machine runs it.

## Usage

Run directly to regenerate the 5-post review batch into `batch_output/`:

```
pip install pillow numpy
python3 generate_post.py
```

Or import the function for one-off posts:

```python
from generate_post import generate_post

generate_post(
    headline_lines=["Precios en", "pesos", "dominicanos.", "Como debe ser."],
    footer_text="Sin conversiones, sin sorpresas · tcgrd.com",
    output_path="out/pricing_post.png",
    style="dark",
    eyebrow_text="Mercado local",
    accent_underline_line=2,
)
```

## The 5 review posts (content pillars)

1. `01_manifesto_gradient.png` — brand manifesto (gradient style)
2. `02_credibility_dark.png` — platform credibility (dark style, underline accent)
3. `03_market_pricing_dark.png` — local-currency pricing (dark style, eyebrow + underline)
4. `04_seller_reviews_gradient.png` — trust via the review system (gradient style, eyebrow)
5. `05_how_it_works_dark.png` — product flow: list → offer/buy → WhatsApp (dark style, eyebrow)

**Note on content honesty:** TCGM is pre-launch with no real transaction
volume or user testimonials yet. Posts 3-5 deliberately avoid fabricated
stats or quotes — they lean on things that are actually true today (real
local-currency pricing, the actual review mechanism, the actual product
flow) rather than claims that would need evidence. Once there's real
activity, swap in real numbers/testimonials — the original stat-post and
testimonial-post structures (`eyebrow_text` + `accent_underline_line`,
or `eyebrow_text` alone) are still there in the function, just not used
with fake data anymore.

## Next steps (not done here)

- n8n workflow: data fetch → image gen (call `generate_post`) → caption gen
- OpenAI API key for caption generation
- Instagram posting via Meta Graph API — on hold until the Facebook Page
  admin situation is resolved
