# Format DNA

Status: confirmed by Alejandro (Step 2 gate), look locked after Round 2.

## The locked format

Vitrina de producto, layout B. It comes from reference B, with the second slide's teaching idea from reference A.

**Kept from B:** one product hero per slide, real product shown as proof, smooth glowing dark surface with no grain,
bottom-left text on the cover, sentence-case headline, the swipe prompt with chevrons.

**Kept from A:** a single accent word in the headline, callouts that point at the one thing that matters, a slide that
explains the flow in pieces.

**Changed:** the phone became a browser frame and a pulled-out listing row. Real screens became pieces redrawn from
the site's code (`lib/ui.py`). Every carousel ends on our own closing slide with one ask, by default "Link en la bio".

**Dropped from A:** grain and light leak, red, serif italic, top-centred caps, the script window with grey lines, the
comment-keyword ending.

**Dropped from B:** purple gradient, tilted phones, the fade-out at the bottom of the hero, Alt's claims.

The notes below are the original study, kept for reference.

This records format only. The topics, wording, numbers and logos in these references are not ours to reuse.
Sizes and colours are estimates from looking at the images, not measurements.

## The references

Both sets are 1080x1350 (4:5). The filenames do not carry the slide order, so the order below is inferred from
the content.

### A: `carousel 1/` (dark explainer, signed "K", about video hooks)

| Slide | Beat | File starts with |
|---|---|---|
| 1 | Hook | 876928666 |
| 2 | List of the 6 items, answers blurred | 877117566 |
| 3 to 8 | One numbered item per slide | 871215749, 874466812, 877396033, 876812948, 874775031, 879454186 |
| 9 | Closing ask | 873549197 |

### B: `web posts/` (Alt, a trading card marketplace, about trust features)

| Slide | Beat | File starts with |
|---|---|---|
| 1 | Cover with swipe prompt | 840519929 |
| 2 | Buyer Verification | 840589507 |
| 3 | Bidder Transparency | 839670775 |
| 4 | Payment Status | 840189606 |
| 5 | Immediate Payouts | 839670788 |

The set has 5 slides and no closing slide. Alejandro left the order to Claude, so slides 2 to 5 follow the life of
a sale: verify, bid, pay, get paid. Tcg.rd carousels add their own closing slide with "Link en la bio".

## Reference A in detail

**Background and texture**
- Near-black with heavy, clearly visible film grain on every slide.
- One soft grey light leak in a corner. It moves between slides, so the set feels shot rather than templated.

**Type**
- Headline: heavy grotesk, all caps, very tight tracking, centred, about 75px. It sits at the top and takes one
  or two lines.
- Accent face: a high-contrast condensed serif italic in red, larger than the grotesk (about 90px). Used only on
  the big moments: hook, list intro and closing keyword.
- Subhead: medium-weight grotesk, sentence case, centred, white, about 40px, two lines.

**Accents**
- One colour does the work: pure red (about #e60000).
- On numbered slides the last word or two of the headline turns red in the same grotesk.
- On the hook, one phrase in each sentence turns red.
- Yellow is a second, functional colour inside the diagrams only. Green appears once, for one payoff label.

**Visuals**
- One diagram per slide, built from one recurring object: a "Video Script" window. It teaches the idea and gives
  the set continuity.
- Dark window with a thin light border and a slight bevel. Grey bars stand in for text, and glowing coloured bars
  show the part that matters.
- Red gradient pills with a bevel and light outline, often sitting as tabs on top of a card.
- Dashed curved lines and small connectors link the parts of a diagram.
- Dimmed screenshots used as a backdrop, with a sharp callout card laid over them.
- Phone frames, plus one person figure and one lock icon on the hook.

**Body slide pattern**
- Number and name at the top, one or two sentences explaining it, then the diagram in the middle.
- There is no takeaway line at the bottom. The hook is the only slide with one.

**List slide**
- Six stacked rows with a red left edge, a bold number and a blurred label. The blur makes you swipe for the
  answers.

**Signature**
- Small hand-drawn scribble, low opacity, centred at the bottom of every slide (about y 1245).

**Closing slide**
- Almost empty: centred text with a soft red glow behind one serif italic keyword. No visual at all.
- The ask is "Comment [keyword]" for a guide.

## Reference B in detail

**Background and texture**
- Smooth gradient with no grain: deep indigo to near-black, with a violet bloom that burns out to white in one top
  corner.
- The bloom swaps between top left and top right across slides.
- Softer violet lift at bottom right, and a faint magenta touch at bottom left.

**Hero**
- One large phone per slide showing a real product screen. It takes up about 75% of the height.
- The phone is either straight or tilted in perspective.
- Its bottom fades into the background, which leaves a clean area for the text. It never sits as a complete object
  with a hard edge.
- The real screens are the proof: real cards, prices and bid histories.

**Type**
- Everything is left-aligned at about x 60, anchored to the bottom.
- Feature title: bold grotesk, sentence case, very tight tracking, about 72px, one line.
- Body: regular weight, tight tracking, about 34px, two or three lines.
- Cover headline: bold caps, three lines, about 78px, taking the bottom third.

**Accents**
- Very few. The gradient carries the colour and the text stays white.
- One small orange-red "NEW!" kicker above a title.

**Body slide pattern**
- Phone with a real screen, then the feature name, then a plain explanation of what it does for you.

**Signature**
- Logo at top left on the cover only. No handle on the body slides.

**Swipe prompt**
- Tracked caps "SWIPE TO SEE" at bottom left and three glowing chevrons at bottom right, on the cover.

## What the two share

- 4:5, dark, one idea per slide, one main visual per slide.
- White text does the reading and a single accent colour does the pointing.
- Very tight, heavy grotesk headlines.
- The visual proves or explains the claim. It is never decoration.

## Where they differ

| | A | B |
|---|---|---|
| Mood | Gritty, editorial | Clean, premium product |
| Surface | Grain and light leak | Smooth glowing gradient |
| Text position | Top, centred | Bottom, left-aligned |
| Visual | Built diagrams | Real screens in a phone |
| Accent | Red and a serif italic | Almost none |
| Best for | Explaining how something works | Showing the real product |

## Dropped or changed for Tcg.rd

Alejandro confirmed all of these.

1. **Comment-keyword closing (A):** replaced by a statement slide with one ask: "Link en la bio", "Síguenos" or
   "Guarda este post".
2. **Purple gradient and pure red:** ported to the Tcg.rd colours in `../marca/tcgrd_brand.json`. The structure stays and
   the hues change.
3. **Their specific claims (B):** real-time payment status, payouts and buyer deposits describe Alt's product.
   Tcg.rd deals close over WhatsApp, so we only show what Tcg.rd really does, and no invented numbers.
4. **Scribble signature (A):** replaced by @tcg.rd, small at the bottom of every slide.
5. **Stock person figure and icons (A):** left out unless a slide really needs one.
6. **Blurred list answers (A):** dropped from the default format. It could still be used as a teaser when the
   answers really are on the next slides.

## Things to keep in mind for later steps

- **Type:** both references use a tight heavy grotesk, while the Tcg.rd brand face is JetBrains Mono. Not decided
  yet: Round 1 tests both (see below).
- **Real imagery:** B depends on real screens and real cards, so its look needs real Tcg.rd site screenshots and
  card photos in `assets/images/`. Phone frames can be drawn, but what is on the screen must be a real capture.
- **Slide types:** the manual's list has no type yet for a phone hero with a bottom fade, or for a diagram window.
  If the locked look needs them, they get added in Step 6.

## Round 1 requirements from Alejandro

- At least one option with a heavy free OFL sans-serif for headlines, and JetBrains Mono for small labels and the
  handle.
- At least one option all in JetBrains Mono.
- One option that mixes both formats: product slides like B, explainer slides like A.
- The logo is `../marca/Solo-logo.png`.
