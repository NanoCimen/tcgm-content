# Tcg.rd brand for carousels

Status: confirmed and locked by Alejandro (Step 5 gate).
Source of truth for values: `tcgrd_brand.json`. Layout tokens: `../motor/lib/theme.py`.

## The locked look: Vitrina de producto, layout B

- **Cover (`hook`):** the whole card, tilted, in front of its listing row. The row sits in a green callout border with
  name, set, whole RD$ price and Comprar. Below it: small kicker, sentence-case headline with one word in green, one
  sub line, "Desliza" with three chevrons, and the handle. Logo at top left.
- **Second slide (`flow`):** headline and sentence on top, then the real flow pieces (Subir cartas, the RD$ field,
  WhatsApp comprador), then the three small step boxes.
- **Surface:** smooth dark green (#031009) with light from the top right. No grain, grid or scanlines. On body slides the
  corner light is smaller, so the green accent stays readable.
- **Type:** Inter heavy for headlines and body. JetBrains Mono for small labels, the handle and everything inside the
  interface pieces.
- **Accent:** brand green #00e559, on one word or phrase per headline.
- **Cards and frames:** glass boxes for steps and facts. The browser frame and the green callout border stay.

**Dropped:** grain, red accent, explainer window and placeholder lines, serif italic, all-mono headlines, the light
variant, full cropped card art as background, video frames and screenshots of the interface, USD and decimal prices,
the flag line in listing rows.

## Identity

- **Handle:** @tcg.rd, small, at the bottom of every slide.
- **Logo:** `Solo-logo.png`, three angled ellipses in a mint gradient (about #00ff97 to #00ffe1) on a
  transparent background. The file is only 282x266, so it blurs if placed much larger than that. For big use, the
  mark is redrawn as shapes.
- **Name in copy:** Tcg.rd, always, matching @tcg.rd. "TCG RD" only as a footer-style wordmark if a design uses one.
- **Website:** https://tcgrd.yap.net.do/ (live).

## What it is

The marketplace to buy and sell trading cards in the Dominican Republic. Prices in RD$, deals closed over WhatsApp.
It is peer to peer: collectors dealing with collectors, not a store.

Launch status: live and newly launched. No real numbers to quote yet.

## Colour roles

| Role | Value |
|---|---|
| Background | #0a0a0a (near-black, not pure black) |
| Primary accent, buttons | #00e559 (brand green) |
| Glow and neon text | rgb(16, 220, 120) (softer on purpose, "not pure neon") |
| Glitch flourish | #ff2b6d red and #00e5ff cyan, as a single signature touch, never all over |
| Text | White, with gray-400 and gray-500 for secondary copy |

Collection gradients, for future collection posts: Magic amber, One Piece cyan, Yu-Gi-Oh! purple, each through
gray-900 to black. Pokémon uses the core green.

## Type

Locked: Inter for headlines and body, JetBrains Mono for small labels, the handle and interface pieces. Both are free,
in `fonts/`.

The site's habits: headlines tight (-0.02em), section headers uppercase, small labels uppercase with wide tracking.

## Effects from the site

- Neon green glow on headings, kept restrained.
- Three large blurred green circles as ambient background glow, at low opacity.
- Glass cards: white at 4% opacity, 10% white border, 24px corners.
- Red and cyan channel split on the "TCG RD" wordmark, used once.
- Scrambled numbers where no real count exists yet. This is the product's own way of never showing a fake stat, and
  it can be reused in carousels.
- "//" as a separator, a small technical detail from the footer.

## Voice

- Neutral, clear Spanish with "tú", short. No Dominican slang or informal expressions, in any carousel.
- Direct action verbs: Sube, Compra, Vende, Gestiona.
- Collector to collector, not corporate.
- Honest about what is unfinished: "Próximamente" is said plainly.
- Warm but practical, like the WhatsApp templates: a friendly opener, then the concrete next step.

## Site copy to reuse

- "La forma más sencilla de comprar y vender cartas"
- "Sube tus cartas, compra, vende y conecta con otros coleccionistas de toda República Dominicana, rápido y seguro."
  (The site has an em dash before "rápido". Carousels use a comma, since em dashes are not allowed.)
- "Sube tus cartas para vender"
- "Compra las cartas que te interesan"
- "Gestiona tu colección y recibe ofertas"
- "Sé el primero en enterarte"

## What we can claim today

- **Can say:** prices shown in RD$, deals closed over WhatsApp, the review system, Pokémon live.
- **Only as "Próximamente":** Magic, One Piece, Yu-Gi-Oh!.
- **Never:** invented numbers, sales, users, reviews or testimonials.
- **Leave out for now:** the "Identificar" step of the sell flow (Foto, Identificar, Precio, Listo). The old audit
  says AI card identification was turned off, and what the step does today is unconfirmed.

**Price format:** RD$ with es-DO thousands separators and no decimals, like RD$1,500 (format example only, not a real
price). Never raw USD.

## Imagery

- Real site screenshots and real card photos only, stored in `../assets/images/`, each with a `sources` entry. No
  AI-generated images. Blur any private user names.
- Drawn elements are fine: type, card shapes, phone frames, the logo mark.
- **App screens:** Alejandro's decision replaces screenshots and video frames. Interface pieces are redrawn from the
  TCGM source code by `../motor/lib/ui.py` (see `../motor/assets/ui/SOURCES.md`), with only pieces and states that exist on the
  site. This overrides the build manual's "never generated UI" rule for these pieces.
- **Screens on slides:** fewer rows, zoomed in, so the RD$ price reads on a phone. No frames showing decimals or USD:
  prefer whole prices like RD$150. Alejandro is fixing the site's price format separately. Listings are fine to show.
- **Card images:** his own photos, or cards he confirms he's allowed to use. He directed using official card images
  from the Pokémon TCG API, the source the site uses: they live in `../motor/assets/cards/`, with `SOURCES.md` there. Show
  each card whole, as a product. Never crop the artwork for decoration.
- **Web images:** no web images in posts: Pokémon TCG API card images only, shown whole.

## Calls to action

No comment-keyword automation. Every carousel ends on a closing statement slide with one ask, chosen per carousel:
"Link en la bio", "Síguenos" or "Guarda este post". Alejandro's default for now is "Link en la bio".

## Content pillars

1. How it works: list, offer or buy, WhatsApp
2. Local RD$ pricing
3. Trust: the review system
4. New collections
5. Launch news
6. Collector tips

## Topics for the design rounds

1. Round 1: an introduction to what Tcg.rd is.
2. Round 2: "Cómo vender tus cartas en Tcg.rd".
