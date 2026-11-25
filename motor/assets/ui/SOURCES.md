# UI sources

`lib/ui.py` redraws Tcg.rd interface pieces from the TCGM source code. These are drawings, not screenshots.

| Piece | Source in F:\Alejandro\Documents\Projects\TCGM |
|---|---|
| `listing_row` | `components/collection/PokemonCollectionPage.tsx`, `MobileCardRow` |
| `comprar` | same file, `CardRow` and `MobileCardRow` |
| `offer_modal`, `offer_field` | `components/cards/CardDetailClient.tsx`, offer modal |
| `subir_cartas`, `whatsapp` | `components/dashboard/MyCardsDashboard.tsx` |
| `accepted_offer` | `components/dashboard/MyCardsDashboard.tsx`, offer card, accepted state, seller's view |
| Empty thumbnail | `components/marketplace/CardThumbnail.tsx` |
| Colours and font | `tailwind.config.ts`, `app/globals.css`, Tailwind default grays |
| `icons/*.svg` | `node_modules/lucide-react` v1.17.0 (ISC license): Zap, Plus, MessageCircle, X |

Left out on purpose: the USD line under prices and the "precio de lista" hint (Alejandro is changing the price
format), the language flag line in the row, and on `accepted_offer` the buyer's name, the list price and the delivery
button.

## `whatsapp_chat`

A drawing of a WhatsApp chat in its dark theme, not a screenshot and not a Tcg.rd screen. The first message must be the
text the site writes, from `lib/marketplace/whatsapp.ts`: `openBuyNowWhatsApp` (buyer to seller),
`openOfferAcceptedWhatsApp` (seller to buyer) or `openOfferAcceptedBuyerWhatsApp` (buyer to seller). It keeps the site's
"TCGRD" spelling and WhatsApp's bold. Later messages are illustrative, so the header status always says "Chat de ejemplo",
and names are made up, never real users.
