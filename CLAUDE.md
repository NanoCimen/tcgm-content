# Rules for agents in TCGRD-content

This repo only tracks post performance, writes captions, and makes reels and carousels from inspiration Alejandro
sends. Layout and usage: `README.md`. Carousel and reel workflow: `.claude/skills/instagram-carousel/SKILL.md`.

## Paths (older skills, including the account skill `/instagram-plan-tcgrd`, may still name the old ones)

| Old | Now |
|---|---|
| `carousels/workspace/<date>-<slug>/`, `carousels/delivery/<slug>/`, `carousels/examples/<slug>.json` | `posts/<YYYY-MM-DD>-<slug>/` |
| `content/captions/<slug>.md`, `delivery/<slug>/caption.txt` | `posts/<…>/caption.md` |
| `delivery/<slug>/SOURCES.md` | `posts/<…>/fuentes.md` |
| `content/calendar.md`, `content/insights.md` | `rendimiento/calendar.md`, `rendimiento/insights.md` |
| `content/references/`, `content/trends/` | `inspiracion/` |
| `carousels/inspiration/` | `inspiracion/` |
| `carousels/brand/BRAND.md`, `tcgrd_brand.json`, `Solo-logo.png`, `fonts/` | `marca/` |
| `carousels/render.py`, `lib/`, `bin/`, `assets/`, `tools/`, `motion/`, `.venv` | `motor/` |
| `TCGM-TODO.md` | `F:\Alejandro\Documents\Projects\TCGM\TCGRD-CONTENT-TODO.md` |

Status lives on the first line of each `caption.md`: `Estado: idea`, `listo` or `publicado · <date>`. Never re-render
or edit the slides of a `publicado` post. `archivo/` is read-only history.

## Brand

- Look, tokens and slide types are locked (`marca/BRAND.md`, `inspiracion/FORMAT-DNA.md`, `motor/lib/theme.py`). Don't
  redesign for one post.
- The name is always "Tcg.rd"; the handle is @tcg.rd.
- Card art: official Pokémon TCG API images only, shown whole. Never photos Alejandro took, including his listing
  photos. Clips he records for reels are the one exception (`motor/bin/brand_clip.py`).
- New posts are silent 1080x1920 reels. One topic = one post: check `posts/` and `rendimiento/calendar.md` before
  planning, and ask if unsure.
- Always show the caption (A and B) together with the post.

## Language

Neutral, clear Spanish with "tú". No Dominican slang, no em dashes, sentence case. Prices are whole RD$ with es-DO
separators (RD$1,200), never USD or decimals in posts.

## Verify against the live site

Every claim about how Tcg.rd works, and every card and price shown as real, is checked against the live site
(https://tcgrd.yap.net.do/) or the TCGM code (`F:\Alejandro\Documents\Projects\TCGM`) before it goes in a post. If a card
isn't live, mark it "Ejemplo". Write down what you checked and when in `source.txt`.

## No scraping

Don't scrape or bulk-fetch Instagram, LinkedIn or any other site. Inspiration comes from what Alejandro saves into
`inspiracion/`. The only automated fetches are single card lookups on the Pokémon TCG API, within its limits.

## Honesty

Tcg.rd is newly launched. No invented numbers, users, sales, reviews or testimonials. If a fact is missing, ask, one
question at a time. When reporting work, say what you verified and what you couldn't.

## Other

Free tools only. Don't commit or push unless asked; commits are authored as Alejandro Cimentada.
