---
name: instagram-carousel
description: Turn an idea or brief into a finished Tcg.rd Instagram carousel in the locked look (1080x1350 slides plus a Spanish caption), using the local Python and Pillow engine. Use when Alejandro asks for a carousel or post for @tcg.rd, or runs /instagram-carousel.
argument-hint: "<idea | brief>"
---

# /instagram-carousel

Request: $ARGUMENTS

Tcg.rd (@tcg.rd) is the marketplace to buy and sell trading cards in the Dominican Republic: prices in RD$, deals closed
over WhatsApp, live at https://tcgrd.yap.net.do/. It is newly launched. The design is decided, so never design again:
a carousel is true words about Tcg.rd, drawn the same way every time.

## Forms

- `/instagram-carousel <idea or brief>`: run the whole flow below.
- `/instagram-carousel render <slug>`: render `posts/*-<slug>/` and show the sheet.
- `/instagram-carousel deliver <slug>`: after Alejandro approves the sheet, set `Estado: listo` in `caption.md` (and
  the reel, if it is one). He sets `publicado` once it's up.

## Rules

- Free only: no paid APIs, services or fonts. If something would cost money, propose the free alternative.
- No scraping of Instagram, LinkedIn or any other site.
- Don't commit or push unless he asks. He posts by hand.
- Ask for facts, never invent them. If the brief lacks a fact a slide needs, ask, one question at a time.
- Don't change the look, the tokens or the slide layouts to suit one carousel. Add a slide type only when a beat needs
  one and he agrees.

## Flow

Work from `motor/`, always with `.venv\Scripts\python`. Each post lives in `posts/<YYYY-MM-DD>-<slug>/` (the
planned publish date): `carousel.json` (spec), `source.txt` (brief), `slides/`, `reel.mp4` + `portada.jpg` for a reel,
`caption.md` (first line `Estado: idea | listo | publicado`, then A/B and the choice), `fuentes.md`.

1. **Source.** `.venv\Scripts\python bin\new_carousel.py <slug> [YYYY-MM-DD]` creates `posts/<date>-<slug>/` with
   `Estado: idea`. Save the brief (and what he sent from `inspiracion/`) in `source.txt`.
2. **Outline.** 5 to 8 slides: hook, one new idea per body slide, closing statement with one ask. No idea twice.
3. **Spec.** Write `carousel.json`, replacing every scaffold TODO.
4. **Imagery.** Add card images (see Imagery) and one `sources` entry per asset. Before picking cards, list what's taken:
   `grep -rhoE "assets/cards/[a-z0-9-]+\.png" ../posts ../archivo --include=carousel.json | sort -u`.
   Every card in a new carousel must be one that list doesn't have.
   After downloading a card, run `.venv\Scripts\python bin\upscale_cards.py`: it builds a 4x Real-ESRGAN master in
   `assets/cards/4x/` (free, local, GPU), which the engine uses automatically instead of the small API image.
5. **Render.** `render.py ..\posts\<folder> --check`, then render. Fix every warning.
6. **Review yourself.** Read `slides\sheet.jpg` and every slide at full size, and fix what you see.
7. **Show him** the sheet, the full-size hook and the caption (written with `/instagram-plan-tcgrd caption <slug>`, A and B). Flag anything you could not verify. Wait.
8. **Ready** after he approves: set `Estado: listo` in `caption.md`. Nothing is copied anywhere else; the post folder
   is the delivery.

```
.venv\Scripts\python render.py ..\posts\<folder> --check
.venv\Scripts\python render.py ..\posts\<folder>
.venv\Scripts\python render.py ..\posts\<folder> --only 3,5
```

Output is `slides\slide-01.png` onward (posting order), `slides\sheet.jpg`, and `fuentes.md` in the post folder. The
engine is deterministic and skips slides that didn't change. Never re-render a `publicado` post: its slides are what
went out.

## The look: Vitrina de producto

Smooth dark green (#031009) with green light from the top right, no grain, grid or scanlines. On body slides the corner
light is smaller so the accent stays readable. Inter heavy for headlines and body. JetBrains Mono for small labels, the
handle and everything inside interface pieces. Brand green #00e559 on one word or phrase per headline, written
`*like this*`. The cover shows the whole card, tilted, in front of its listing row inside a green callout border, with a
sentence-case headline below. Body slides have the headline at the top, the takeaway on a fixed bottom baseline, the
visual centred between them, and @tcg.rd small at the bottom right. All tokens live in `motor/lib/theme.py`, and
brand colours come from `marca/tcgrd_brand.json`.

## Slide types

| type | required | optional | for |
|---|---|---|---|
| hook | kicker, head | sub, hero | first slide |
| flow | head, pieces | sub, steps, foot | real interface pieces, with step boxes or a takeaway |
| listing | rows | head, foot, hover | listing rows in the browser frame |
| card | src, name, price | set, head, foot | one whole card with its listing row |
| compare | left, right | head, foot, labels | two columns, with optional small row labels |
| steps | steps | head, foot | 2 to 4 numbered steps |
| rows | rows | head, foot | label and value boxes |
| recap | items | head, foot | stacked pills |
| image | src | kicker, accent, focus | full-bleed own photo; never card art |
| statement | head | sub | one big claim, also the closing ask |

**Field shapes.**
- hero: `{"kind": "listing", "card": path, "name": "", "set": "", "price": "RD$150"}` , `{"kind": "photo", "src": path}` or `{"kind": "logo"}` (the mark as the main image)
- listing rows: `[name, set, "RD$150", card path or omitted]`
- flow steps: `[["1. Sube", "Foto y precio"], ...]`. steps slide: `[[title, line], ...]`. rows: `[[label, value], ...]`
- compare: `"labels": ["Alcance", ...]`, `"left": {"title": "", "items": [...]}`, `"right"` the same. Labels and both columns
  need the same number of rows.

**Pieces for flow.** Each is `{"piece": name, ...}`, drawn by `lib/ui.py` from the TCGM source code:
- `subir_cartas`, `comprar`
- `offer_field`: offer, optional width
- `whatsapp`: optional label; "WhatsApp comprador" and "WhatsApp vendedor" exist on the site
- `offer_modal`: name, set, offer
- `listing_row`, `accepted_offer`: card, name, set, price
- `whatsapp_chat`: contact, status, messages `[{"from": "me" or "them", "time": "", "text": ""}]`. The first message is the
  real text from `lib/marketplace/whatsapp.ts`, `*bold*` as on WhatsApp. The rest is illustrative, so status is "Chat de
  ejemplo" and names are made up.

## Schema

```json
{
  "slug": "como-vender",
  "handle": "@tcg.rd",
  "source": {"kind": "idea", "ref": "brief from Alejandro", "transcript": "source.txt"},
  "caption": "First line is the hook plus the ask. Link en la bio.\n\nThen two to four short lines.",
  "cta": "link",
  "sources": [{"asset": "assets/cards/base3-55-slowpoke.png", "provenance": "where it came from"}],
  "slides": [
    {"type": "hook", "kicker": "Vende en Tcg.rd", "head": "Cómo vender tus *cartas* en Tcg.rd", "sub": "En 3 pasos.",
     "hero": {"kind": "listing", "card": "assets/cards/base3-55-slowpoke.png", "name": "Slowpoke", "set": "Fossil", "price": "RD$150"}},
    {"type": "flow", "head": "Paso 1: *Sube tu carta*", "foot": "Con tu precio en RD$.", "pieces": [{"piece": "subir_cartas"}]},
    {"type": "statement", "head": "Empieza *hoy*", "sub": "Link en la bio"}
  ]
}
```

`cta` is `link`, `follow` or `save`, and the closing `sub` must match: "Link en la bio", "Síguenos" or "Guarda este post".
Default is `link`. Asset paths resolve from the post folder, then from `motor/`.

The lint fails on: unknown type, missing field or asset, an asset with no sources entry, an em dash, a hashtag in the
caption, more than 20 slides, a scaffold placeholder, decimals, raw USD, a price not in RD$ format, or card art on an
image slide. It warns on: no hook first, no closing statement last, an unbalanced `*`, overflow, a visual filling under
50% of its zone, a closing ask that doesn't match `cta`, and two slides in a row with the same type and idea. Treat
every warning as a fix.

## Copy rules

- Neutral, clear Spanish with "tú", short. No Dominican slang or informal expressions. Sentence case in body and caption.
- The name is always "Tcg.rd" in copy.
- Every claim is true today. No invented numbers, users, sales, reviews or testimonials. If a claim depends on how the
  site behaves, check the code or the live site first.
- One claim per slide. Headlines two to three lines, takeaways one to two.
- Direct verbs: Sube, Compra, Vende, Gestiona. Collector to collector, never corporate.
- Live today: Pokémon. Magic, One Piece and Yu-Gi-Oh! only as "Próximamente".
- Prices are whole RD$ with es-DO separators: RD$1,200. Never USD or decimals.
- Caption: first line is the hook plus the ask, then two to four short lines. No hashtags, no em dashes anywhere.
- The ask is one closing slide. No comment-keyword automation.
- Leave out the sell flow's "Identificar" step; what it does today is unconfirmed.

## Imagery

- **Interface:** use `lib/ui.py` pieces, not screenshots or video frames. Only draw pieces and states that exist on the
  site. To add one, read the real component in `F:\Alejandro\Documents\Projects\TCGM` first, take exact values from it,
  and record it in `assets/ui/SOURCES.md`. No real user names or emails.
- **Cards:** official images from the Pokémon TCG API only. He accepted the rights risk for listing-style use only. Any
  other use needs a new decision from him.
- **Never use photos Alejandro has taken**, including the card photos he uploaded to his own listings on the site. If the
  official image can't be fetched, wait or ask; don't fall back to his photos.
- **Getting a card:** look it up by id at `https://api.pokemontcg.io/v2/cards/<id>` (or search by name if the id route
  fails), within its limits (1,000 requests a day and 30 a minute without a key). Download only the few needed: the
  card's `images.large` URL, which may be on `images.scrydex.com` for newer sets. Save it into `assets/cards/` and add it
  to `assets/cards/SOURCES.md`. The API is sometimes down (503/500); retry later.
- **Upscaling:** card art is drawn larger than the API image, so every card gets a 4x master (`bin/upscale_cards.py`,
  model `realesrgan-x4plus-anime`, binary in `motor/tools/realesrgan/`, gitignored). The engine downsamples it with
  Lanczos. Never edit the original. If the binary is missing, download `realesrgan-ncnn-vulkan` (Windows) from the
  Real-ESRGAN GitHub releases into that folder.
- **Show each card whole, as a product.** Never crop the artwork for decoration.
- **No web images in posts:** Pokémon TCG API card images only, shown whole.

## Lessons

Add one line for every correction he makes.

- A visual that leaves a big gap looks unfinished: let it grow to use its zone.
- Each slide adds one new step. Repetition reads as filler.
- Text on screens must read on a phone: fewer rows, larger.
- Video frames looked blurry, so the interface is redrawn from source.
- Don't show grey placeholder lines.
- Don't repeat the takeaway in the headline.
- Match the view to the story: on the site, a seller doesn't see Comprar on their own card, and the offer window is what
  the buyer sees.
- Say it's one-to-one where it matters: "Cierra directo con el comprador por WhatsApp", never a group.
- A sample listing isn't a real one. Check whether it's live, and tell him if it isn't.
- Tcg.rd supports both RD$ and USD. Buyers see RD$, sellers can list in either. Never say prices are only in pesos or
  fixed, and don't plan site changes for currency.
- Never use photos he has taken, not even his own listing photos from the site. Official API images only (2026-11-18).
- Use different cards across a carousel, not one card on every slide.
- Use new cards in every carousel. Never reuse a card from an earlier one, even if it's already downloaded.
- Don't say "pagar" or hint at paid plans in posts.
- Card images looked soft when enlarged: always build the 4x master before rendering (2026-11-19).
- Always show the caption with the post, every time slides are shown. Never slides alone (2026-11-19).
- Slide count follows the content. It doesn't always need to be 5.
- Don't reuse the same format every time. Pick the cover and visuals for the story: the logo can be the main image, and
  a real-looking chat beats a button. Read the app in `F:\Alejandro\Documents\Projects\TCGM` to see how the process works.
- New content is a reel, never a reused published post (2026-11-24).
- One topic = one post. Before planning, check the topic isn't already published in any format; ask him if unsure
  (como-comprar was built as a reel after it had already been posted, 2026-11-24).

## Examples

- `posts/2026-11-18-como-vender/carousel.json`: the approved full carousel.
- `motor/selftest/all-slide-types.json`: every slide type once, rendered into `motor/selftest/out/`. Re-render it after
  any engine change.
- `marca/BRAND.md` and `inspiracion/FORMAT-DNA.md`: the brand and the locked format.

## Reels (default from 2026-11-24)

New posts go out as reels, not carousels: with 0 followers, carousels got 0 views and a reel got 11. Don't reuse a
published post. Add `"format": "reel"` to the spec (it drops the "Desliza" hint), render the slides as usual, then:

```
.venv\Scripts\python bin\make_reel.py ..\posts\<folder>\slides ..\posts\<folder>\reel.mp4
```

1080x1920, 30 fps, H.264, no audio (he adds a trending song in the app). Each slide holds ~2.6 s with a slow zoom and
pushes left into the next; the last holds 3.2 s. 6 or 7 slides land in 15 to 20 s. The slide sits at 80% scale, 250 px
from the top and 30 px left of centre, clear of Instagram's top bar, caption and right-hand buttons. It also writes
`<slug>-cover.jpg` (first frame) for the reel cover. Reel caption: 2 to 3 lines, "Link en la bio", 5 hashtags at the
end (the spec's `caption` still has none; the reel caption lives in the post's `caption.md`).

Every reel opens on a question hook: the first frame is what people judge in the first second, so the cover headline is
a question ("¿Cuánto pagarías por...?"), not a title. 3 to 4 reels a week; seller-focused reels first while the market
has few cards.

**His own clips.** For videos Alejandro records with his own cards and hands over (allowed since 2026-11-24; never his
photos):

```
.venv\Scripts\python bin\brand_clip.py <clip> <out.mp4> --hook "¿Cuánto pagarías por *esta carta*?" --tag "Carta real · RD$1,200"
```

It fills 1080x1920, adds the logo and @tcg.rd, the hook for the first 3 s (`--hook-for`), and "Link en la bio" for the
last 2.5 s (`--cta`), with no audio unless `--keep-audio`. `--start` and `--length` trim. A price in `--tag` must be
the card's real price on the site.

## Posting

By hand: copy `reel.mp4` (or the PNGs in `slides/`, in order) from `posts/<folder>/` to the phone and paste the
chosen caption from `caption.md`. Then set `Estado: publicado · <date>` and log it in `rendimiento/calendar.md`.
