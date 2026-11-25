# Tcg.rd content

Content for [@tcg.rd](https://www.instagram.com/tcg.rd/), the marketplace to buy and sell trading cards in the
Dominican Republic. This repo does three things: **track how posts perform**, **write captions**, and **make reels and
carousels from inspiration you send**.

## Folders

| Folder | What's in it |
|---|---|
| `inspiracion/` | What you send (screenshots, posts you liked) and `FORMAT-DNA.md`, the locked format |
| `posts/<YYYY-MM-DD>-<slug>/` | One folder per post, dated by publish day (see below) |
| `rendimiento/` | `calendar.md` (plan + what went out) and `insights.md` (numbers from the app) |
| `marca/` | `tcgrd_brand.json`, `BRAND.md`, logo, fonts |
| `motor/` | The renderer (`render.py`, `lib/`, `bin/`), card and UI assets, Real-ESRGAN, Remotion (`motion/`), `.venv` |
| `archivo/` | Old manuals and posts that will never go out. Read-only |

Each post folder: `carousel.json` (spec), `source.txt` (brief), `slides/slide-01.png`…, `reel.mp4` + `portada.jpg`
(reels), `caption.md` (first line `Estado: idea | listo | publicado`, then caption A/B and the choice), `fuentes.md`
(where each image came from).

## How to use it (in Claude Code, from this folder)

1. **New post:** drop the inspiration in `inspiracion/` and run `/instagram-carousel <idea>`. You get the sheet, the
   hook and caption A/B to approve. New posts are silent 1080x1920 reels by default.
2. **Approve:** `/instagram-carousel deliver <slug>` marks it `listo`.
3. **Post by hand:** copy `reel.mp4` (or the slides in order) to the phone, paste the chosen caption, then set
   `Estado: publicado · <date>`.
4. **Captions and calendar:** `/instagram-plan-tcgrd` (calendar), `… caption <slug>`, `… review` after filling
   `rendimiento/insights.md` from the app's Insights (wait 2 days after posting).

## By hand

From `motor/`:

```
.venv\Scripts\python bin\new_carousel.py <slug> [YYYY-MM-DD]
.venv\Scripts\python render.py ..\posts\<folder> --check
.venv\Scripts\python render.py ..\posts\<folder>
.venv\Scripts\python bin\make_reel.py ..\posts\<folder>\slides ..\posts\<folder>\reel.mp4
.venv\Scripts\python bin\brand_clip.py <your clip> <out.mp4> --hook "¿…?"
.venv\Scripts\python render.py selftest\all-slide-types.json     # self-test after any engine change
```

Rules for agents are in `CLAUDE.md`; the full carousel/reel workflow is in `.claude/skills/instagram-carousel/SKILL.md`.
