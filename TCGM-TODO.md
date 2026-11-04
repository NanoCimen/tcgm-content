# TCGM TODO

Site changes the content needs. Code lives in `F:\Alejandro\Documents\Projects\TCGM`.

## Before posting `precios-en-pesos`: show whole pesos (RD$1,200.06 → RD$1,200)

This is the one site fix. The carousel shows RD$1,200 and RD$669, while the market and the card page show RD$1,200.06
and RD$669.06.

**Cause:** prices are stored as USD in `price_usd numeric(10,2)`. RD$1,200 / 59 is saved as 20.34, and 20.34 x 59 shows
as 1,200.06.

**Change `maximumFractionDigits` and `minimumFractionDigits` to 0 in:**

- `lib/marketplace/utils.ts:14`, `formatPrice`: market, search, card page, wishlist. This one fixes the slides.
- `components/dashboard/MyCardsDashboard.tsx:117`, `formatDOP`
- `components/sell/PriceDetails.tsx:668`, lowest current price
- `components/sell/PriceDetails.tsx:739`, USD to RD$ calculator
- `components/sell/SuccessStep.tsx:66`, price after uploading a card

**Already whole, no change:** `components/collection/PokemonCollectionPage.tsx:87`,
`components/collection/ActivityPanel.tsx:9`, `lib/marketplace/whatsapp.ts:5`.

**Display only.** Don't change `price_usd`, the rate, or which currency each field takes. RD$ and USD both stay.

**Check after the fix:** the live market shows Meowth at RD$1,200 and Slakoth at RD$669, the prices on the slides.
