---
name: instagram-carousel-tcgrd
description: Free, local build manual for a /instagram-carousel skill for Tcg.rd (@tcg.rd). Claude studies screenshots of carousels Alejandro likes, designs five looks in the Tcg.rd brand, locks the one he picks, then turns any marketplace idea into finished 1080x1350 slides plus a Spanish caption. Python + Pillow only, no paid services, no scraping.
---

# Tcg.rd Instagram carousels (free version)

Adapted from a public "Unlimited Instagram Carousels with Claude Code" build file, changed for Tcg.rd:
no paid APIs, no Instagram scraping, Windows, Spanish content, a marketplace instead of a content creator.

The whole system in one line:

screenshots of carousels you like -> Claude reads their format -> five looks in the Tcg.rd brand, you pick
-> three layouts, you pick -> a renderer for that look -> /instagram-carousel <idea or brief>
-> slides + caption -> post by hand.

## How to use this

Open Claude Code in `F:\Alejandro\Documents\Projects\TCGRD-content` and say:

> Read instagram-carousel-tcgrd.md and set it up for me.

## If you are Claude Code reading this

You are building Alejandro's carousel system with him, one step at a time. Rules for the whole build:

- Work through Steps 1 to 8 in order. Every step ends at a **GATE**: show what you made, ask, and wait.
  Never run two rounds at once, and never pick a design for him.
- One question at a time. Talk to him in Spanish or English (he uses both); all slide text and captions
  are in Spanish (Dominican Republic, natural "tú").
- **Free only.** No HikerAPI, no OpenAI or other image APIs, no Canva, no paid fonts, no paid services of
  any kind. If something would cost money, don't do it; propose the free alternative.
- **No scraping.** Never fetch Instagram, LinkedIn or any other site's data with scripts. Reference
  carousels arrive as screenshots he puts in `carousels/inspiration/`.
- Normal permissions. Do not ask him to enable bypass-permissions mode; he approves commands as they come.
- Look at every image you render before you show it (you can read PNGs) and fix what you can see first.
- No em dashes in anything you write: slides, captions, files.
- Honesty: Tcg.rd is newly launched. Never invent numbers, sales, users, reviews or testimonials. Only
  claims that are true today (see `README.md`, "Note on content honesty").
- Don't commit or push to git unless he asks. Never use the NanoCimen account; commits go as
  Alejandro Cimentada <alejandrocimentadaue@gmail.com>.
- Paths below are relative to `carousels/` inside this folder.

### What already exists in this folder (reuse it)

- `tcgrd_brand.json`: the brand audited from the real site code: colours (brand green, near-black
  #0a0a0a background, glitch red #ff2b6d and cyan #00e5ff), typography, effects (neon glow, glass),
  voice, verbatim site copy, the RD$ price format, the handle @tcg.rd. This is the brand truth.
- `fonts/`: JetBrains Mono (OFL), the site's typeface.
- `Solo-logo.png`: the logo mark.
- `generate_post.py`: an earlier single-post generator (1080x1350). Read it for lessons already learned
  (footer spacing bug, headline auto-size); don't break it, the new engine lives in `carousels/`.
- `batch_output/`, `tcgrd_manifesto.png`, `tcgrd_community_post.png`: earlier posts, useful as a
  "what we had before" reference in Round 1.

## Step 1: Setup (once)

- Check `python --version` (Windows). Need 3.10+. Create a virtual environment in `carousels/`:
  `python -m venv .venv` then `.venv\Scripts\pip install pillow numpy`.
  Run every script as `.venv\Scripts\python` from then on.
- Create the folder layout (see Step 6). Add `.venv/` and `workspace/` to `.gitignore`.

GATE: Pillow imports in the venv.

## Step 2: Study carousels he likes

Ask for 1 to 3 carousels whose *format* he wants (format, not topic). He saves screenshots of every slide,
in order, into `carousels/inspiration/<name>/slide_01.png` onwards. Do not fetch anything from Instagram.

Look at every slide and write `inspiration/FORMAT-DNA.md`: everything a designer would copy. Background and
texture, headline type and weight, how accents work (one highlighted word? a pill? a glow?), one visual per
slide or several, the body-slide pattern (claim, visual, takeaway), decoration, the signature, how the last
slide asks for action.

GATE: he confirms the DNA, or names what to drop.

## Step 3: The brand

Most of this is already in `tcgrd_brand.json`. Read it, then confirm with him one question at a time and
write `brand/BRAND.md`:

- Handle: @tcg.rd (small, at the bottom of every slide).
- Colours and fonts: from `tcgrd_brand.json`. JetBrains Mono for headlines/labels. If an accent face is
  needed, propose free OFL ones only (for example Space Grotesk, Instrument Serif Italic, Bodoni Moda
  Italic) and show them, don't decide.
- Real imagery: photos of real cards, screenshots of the real site (tcgrd.yap.net.do) and the logo. He puts
  them in `assets/`. Screenshots are real captures, never generated UI; blur any private user names.
- What Tcg.rd is and who it's for: the marketplace to buy and sell trading cards in the Dominican
  Republic, prices in RD$, deals closed over WhatsApp. Use the site's own verbatim copy where it fits.
- The call to action: no comment-keyword automation. Carousels end on a statement slide with one ask:
  "Link en la bio", "Síguenos" or "Guarda este post". He picks per carousel.
- Content pillars (from `README.md`): how it works (list -> offer/buy -> WhatsApp), local RD$ pricing,
  trust (the review system), new collections, launch news, collector tips.
- One first topic for the design rounds. Suggest: "Cómo vender tus cartas en Tcg.rd".

GATE: he confirms BRAND.md and the topic.

## Step 4: Round 1: five looks, two slides each

The biggest decision, made with eyes, not adjectives.

- Same topic and the SAME copy in all five, so only the design changes. Slide 1 (hook) and slide 2 (first
  body slide) per option.
- Vary along real axes: pure dark vs a lighter variant; card photo vs site screenshot vs type only;
  neon-green glow accent vs glitch red/cyan accent vs a pill; texture (grain, grid, scanlines, none);
  cards (glass, outlined, window frame).
- Option 1 stays closest to the reference carousel, ported into Tcg.rd colours. Option 2 stays closest to
  the current site. The other three push further.
- Write the drawing primitives first (`lib/draw.py`, Step 6), then the five looks as a throwaway
  `rounds/round1.py`.
- Deliver ONE overview image (five labelled columns, slide 1 above slide 2) plus every slide at full size.

GATE: he picks one and says what he doesn't like about it. Those notes are Round 2's brief.

## Step 5: Round 2: three layouts inside the pick

- Switch to a DIFFERENT topic (for example "Precios en pesos dominicanos" or "Nueva colección"), so the
  look isn't tuned to one subject.
- Three layouts inside the chosen look, slides 1 and 2 each, one overview.
- Imagery: real card photos and real site screenshots only. No AI-generated images in this free version.
  Drawn heroes (type, cards, shapes, the logo mark) are fine.

GATE: he picks one. That's the locked look. Write the locked choices (fonts, colour roles, the look's name,
what was dropped) back into `brand/BRAND.md` and `inspiration/FORMAT-DNA.md`.

## Step 6: Build the engine

Python + Pillow only, no headless browser, deterministic (the same spec renders the same pixels).

```
carousels/
  render.py              CLI: --check, render, --only N, --deliver
  lib/theme.py           every token: colours, fonts, sizes, margins, grain
  lib/draw.py            primitives: canvas, compositing, rich text, glow, cards
  lib/slides.py          one render function per slide type
  lib/spec.py            load, validate, lint
  bin/new_carousel.py    scaffold a carousel folder
  assets/  brand/  inspiration/  examples/
  workspace/<date>-<slug>/   carousel.json, source.txt, assets/, slides/
```

**The spec.** One `carousel.json` per carousel is the whole contract. Text fields take `*accent*` and `\n`:

```json
{
  "slug": "como-vender",
  "handle": "@tcg.rd",
  "source": {"kind": "idea", "ref": "brief from Alejandro", "transcript": "source.txt"},
  "caption": "Vende tus cartas en minutos. Link en la bio.\n\nSube la carta, recibe ofertas y cierra el trato por WhatsApp.",
  "cta": "link",
  "sources": [{"asset": "assets/site-sell-page.png", "provenance": "screenshot of tcgrd.yap.net.do"}],
  "slides": [
    {"type": "hook", "kicker": "VENDE TUS CARTAS", "accent": "en 3 pasos"},
    {"type": "steps", "head": "Así de *sencillo.*",
     "steps": [["Sube", "Foto y precio en RD$"], ["Recibe ofertas", "De coleccionistas en RD"], ["Cierra", "Por WhatsApp"]]},
    {"type": "statement", "head": "Empieza hoy.", "sub": "Link en la bio"}
  ]
}
```

**Slide types** (start with these, add only when a beat needs one):

| type | fields | for |
|---|---|---|
| hook | kicker; accent, sub, hero {kind: photo or screenshot, src} | the first slide |
| image | src; kicker, accent, focus [x, y] | a full-bleed card photo, text on a fade |
| screenshot | src; head, label, foot | a real site screenshot in a framed card |
| card | src, name, price (RD$); head, foot | one trading card with its price, RD$ es-DO format |
| steps | steps [[title, line], ...] 2 to 4; head, foot | numbered steps (how it works) |
| compare | left, right {title, items}; head, foot | before/after, other ways vs Tcg.rd |
| rows | rows [[label, value], ...]; head, foot | a status/feature card |
| recap | items [...]; head, foot | headline over stacked pills |
| statement | head; sub | one big claim, centred; also the closing ask |

Every body slide shares one layout: headline at the top (shrinks to fit three lines), takeaway at the same
bottom baseline on every slide, the visual centred between them, @tcg.rd small at the bottom.

**Tokens.** `lib/theme.py` holds every colour, font, size and margin in final pixels, read from
`tcgrd_brand.json`, so a rebrand is an edit there, never in slide code. Fonts load from `../fonts/`
(JetBrains Mono) and `assets/fonts/` (any extra OFL face); fall back automatically when one is missing.

**The lint** (`--check`, and before every render). Errors: unknown slide type, missing field or asset, an
em dash, a hashtag in the caption, more than 20 slides, a scaffold placeholder left in, a price not in
RD$ format. Warnings: no hook first, no closing statement last, an unbalanced `*`, overflow. Treat every
warning as a fix.

**The CLI:**

```
.venv\Scripts\python render.py workspace\<folder> --check
.venv\Scripts\python render.py workspace\<folder>            # slides\slide-N.png + slides\sheet.jpg
.venv\Scripts\python render.py workspace\<folder> --only 3,5
.venv\Scripts\python render.py workspace\<folder> --deliver  # PNGs slide-01.png.., caption.txt, SOURCES.md
```

Slides are 1080x1350 PNGs (4:5). `sheet.jpg` is the contact sheet reviewed first. `--deliver` writes to
`carousels/delivery/<slug>/`, re-renders any slide whose spec changed, and clears stale PNGs.

**Pillow gotchas** (each one costs a render round): draw at 2x and downsample once with LANCZOS; draw on
RGB canvases and use `ImageDraw.Draw(c, "RGBA")` to blend translucent fills; pad before blurring a glow
or it clips into a rectangle; `putalpha` replaces alpha, so fade by multiplying masks; Pillow has no
letter-spacing, so draw tracked caps character by character with `font.getlength`; create the grain noise
once per process so `--only N` stays identical; run `ImageOps.exif_transpose` on phone photos.

**Self-test:** `examples/all-slide-types.json` holds every slide type once; re-render it after any engine
change.

GATE: show the self-test sheet. He confirms it matches the locked look.

## Step 7: The full carousel

Build the Round 2 topic in full, 5 to 8 slides: hook, one idea per body slide, closing statement with the
ask. Scaffold, write carousel.json, `--check`, render, look at the sheet and the full-size hook, fix every
warning, then show him.

Copy rules:
- Spanish (DR), natural "tú", short. Sentence case in body and caption.
- Every claim is true today. No invented numbers, users, sales or reviews.
- One claim per slide. Headlines two to three lines, takeaways one to two.
- Caption: first line is the hook plus the ask ("Link en la bio"), then two to four short lines.
  No hashtags in the caption (add them in the first comment if he wants), no em dashes.

Once approved, copy carousel.json into `examples/`.

GATE: he approves.

## Step 8: Turn it into /instagram-carousel

Write `.claude/skills/instagram-carousel/SKILL.md` in this folder (TCGRD-content). Frontmatter: name,
description, `argument-hint: "<idea | brief>"`; the request arrives in `$ARGUMENTS`. It must stand on its
own and hold: its forms (`/instagram-carousel <idea>`, plus `render <slug>` and `deliver <slug>`), the flow
below, the look in a paragraph, the slide types, the schema, the copy and imagery rules, a lessons list
that grows with every correction, and pointers to `examples/`.

Acceptance: in a fresh session, `/instagram-carousel` on a third topic produces a clean sheet without
opening this file.

## Using /instagram-carousel

SOURCE (his idea or brief, saved as source.txt; ask for facts, never invent them) -> OUTLINE (5 to 8 slides)
-> SPEC (carousel.json) -> IMAGERY (real card photos and site screenshots into assets/, each with a sources
entry) -> RENDER (--check, render, fix warnings) -> REVIEW (he gets the sheet and the hook) -> DELIVER.

## Posting

By hand: copy the PNGs from `carousels/delivery/<slug>/` to the phone, post them as one carousel in order,
paste caption.txt. Free scheduling is possible later with Meta Business Suite (free), once the Facebook
Page admin situation in README.md is resolved.

## The one rule

Decide the design once, then never design again. After the lock, a carousel is true words about Tcg.rd,
drawn the same way every time, and his only job is to read the sheet and say yes.
