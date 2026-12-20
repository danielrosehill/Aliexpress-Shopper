---
name: find-coupons
description: Find current AliExpress promo codes for an Israel ship-to, try them on the real cart at checkout, and report the best one that actually lowers the total. Never pays. Use on "any coupon codes?", "find a promo code", "can I get this cheaper", and always before telling the user an AliExpress cart is finished or ready.
---

# Find and try AliExpress coupon codes

Run this before calling a cart finished. Coupon sites are often wrong in both directions, so
**the confirm page decides**: on 2026-12-20 `ILAFFD1` was listed as expired on one site and
took US $3 off.

Tier 2 (reversible, no money). Applying a code places no order.

## Procedure

1. **Cart state.** Read the ticked lines and the subtotal. Don't tick, untick or change anything.
2. **Collect codes.** Start with `reference/promo-codes.json` (codes seen before and their last
   result), then check the sources below. Search in English and Hebrew with the current month:
   `AliExpress promo code Israel <month year>`, `קוד קופון אליאקספרס <month year>`.
   Copy only codes printed on a page; never guess or generate variants.
3. **Shortlist, at most 8.** Minimum spend at or below the subtotal, valid for Israel or of unknown
   country, largest discount first. Keep undated and "just expired" codes; drop codes for other
   countries and for new users. Add a seller code if a line's shop has one.
4. **Open checkout** (`open-checkout` step 3). Load `scripts/try-promo.js`, then call
   `await window.aeTryPromo('CODE')` one code at a time, about 2.5 s apart.
5. **Stop at the first `applied`**: the list is ordered by discount. Read the total again.

   | Status | Meaning |
   |---|---|
   | `applied` | The total dropped. Report code, saving, new total |
   | `live-but-below-minimum` | Code is valid, but the *eligible* items are too few. Minimum spend counts only lines marked "Coupons eligible", after discounts |
   | `rejected` | Incorrect, inactive or already used |
   | `unknown` | Read the page before going on |

6. **Leave the confirm page and re-read the cart.** Never click `Pay now`. An applied code stays: on
   2026-12-20 the cart's estimated total kept the discount after leaving, and later rejected codes
   did not remove it. Still name the code, in case the app drops it or the cart changes.
7. **Record results** in `reference/promo-codes.json` (code, terms, status, date) and commit.

Stop and hand over on a captcha or verification prompt.

## Sources (checked 2026-12-20)

| Page | Use |
|---|---|
| `yonahamlatsot.com/coupons/` | Hebrew. Undated "permanent" ILAFFD codes; one worked |
| `jemix.co.il/aliexpress-coupon/` | Hebrew. Israel sale tiers with dates |
| `g-rafa.co.il` (monthly post) | Hebrew. Israel sale tiers (ILCS) |
| `couponsfromchina.com/aliexpress-coupons/` | Announces the next sale's codes early; country often not stated |
| `keeponapp.com/en/aliexpress-coupon-code-israel` | Seller codes only |

Codes come in sale sets. Between sales few work, so if the next sale starts within a few days, say so.

## Don't

- Add items to reach a minimum unless the saving beats the extra spend and goods stay under the
  $75 import line. Offer it; don't do it.
- Claim a coupon brings the goods under $75 for customs. Whether a platform coupon lowers the
  assessed value is not verified here.
- Enter codes on coupon sites, install their extensions, or click through their redirect links.

## Output

    Coupon: ILAFFD1 works, −US $3.00. Total US $80.94 → US $77.94. Already applied to the cart.
    Tried 5. ILAFFD2 (−$6) is live but needs $59 of eligible items.
