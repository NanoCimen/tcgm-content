# Tcg.rd content

Instagram carousels for [@tcg.rd](https://www.instagram.com/tcg.rd/), the marketplace to buy and sell trading cards in
the Dominican Republic: https://tcgrd.yap.net.do/

The look is locked. A carousel is true words about Tcg.rd, drawn the same way every time by a local Python and Pillow
engine: 1080x1350 slides plus a Spanish caption.

## The command

In Claude Code, from this folder:

- `/instagram-carousel <idea or brief>`: outline, spec, render and review, then show the sheet for approval.
- `/instagram-carousel render <slug>`: render a carousel and show the sheet.
- `/instagram-carousel deliver <slug>`: render and write the final files, only after approval.

The rules, slide types and copy rules are in `.claude/skills/instagram-carousel/SKILL.md`.

## By hand

From `carousels/`, with `.venv\Scripts\python`:

```
.venv\Scripts\python bin\new_carousel.py <slug>
.venv\Scripts\python render.py workspace\<folder> --check
.venv\Scripts\python render.py workspace\<folder>
.venv\Scripts\python render.py workspace\<folder> --deliver
```

To post, copy the PNGs from `carousels/delivery/<slug>/` to the phone, post them as one carousel in order, and paste
`caption.txt`.

## Self-test

Every slide type once, never posted. Run it after any engine change, from `carousels/`:

```
.venv\Scripts\python render.py examples\all-slide-types.json --check
.venv\Scripts\python render.py examples\all-slide-types.json
```

## Layout

- `carousels/render.py`, `lib/`, `bin/`: the engine.
- `carousels/examples/`: the approved carousel and the self-test.
- `carousels/brand/BRAND.md`, `carousels/inspiration/FORMAT-DNA.md`: the brand and the locked format.
- `carousels/assets/`: card images and interface sources, each with its `SOURCES.md`.
- `carousels/workspace/`: carousels in progress (not in git). `carousels/delivery/`: finished ones.
- `fonts/`, `tcgrd_brand.json`, `Solo-logo.png`: shared by the engine.
- `instagram-carousel-tcgrd.md`: the original build manual, kept as history. Some files it names no longer exist.

## Notes

- **Content honesty:** Tcg.rd is newly launched. Only claims that are true today, with no invented numbers, sales, users,
  reviews or testimonials. Use real ones once they exist.
- **Scheduling:** posting is by hand. Instagram posting through Meta is on hold until the Facebook Page admin situation
  is resolved.
