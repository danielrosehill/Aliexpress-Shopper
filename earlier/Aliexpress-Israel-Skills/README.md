# AliExpress Israel Skills

A Claude Code plugin of AliExpress shopping skills built for an **Israel-based
buyer**: ship-to Israel in your preferred locale (default EN/USD; ILS and Hebrew
supported, with a guard against the site's drift back to HE/ILS), searches that resolve
**true prices** behind anchored and bundle cards, real delivery promises to Israel, Choice-first search,
Israeli-buyer review filtering, shipping-lane evaluation for Israel, and the $75
customs de-minimis treated as a first-class concern throughout.

Skills drive AliExpress in **the user's own Chrome** via Claude-in-Chrome. Headless
routes are fallbacks, not the default — see
[`reference/browser.md`](reference/browser.md).

As of v1.6.0 the bundle is **no longer read-only**: it can add to the cart, read the
real checkout page, and place an order behind a confirmation gate. What each skill is
allowed to do is set by the [write-action ladder](#write-actions) rather than by a
blanket rule.

## The three ways an AliExpress order fails for an Israeli buyer

The bundle is organised around them:

| Failure | Skills |
|---|---|
| **It gets taxed** — crosses the $75 de-minimis and picks up 18% VAT on the whole order | `find-under-75`, `cart-vat-nudge`, `fetch-listing` |
| **It doesn't arrive, or takes two months** | `ship-options-il`, `free-shipping-only`, `il-reviews-show` |
| **It arrives and can't be used** — wrong plug, wrong voltage, restricted category | `check-il-compatibility` |

Finding the thing in the first place: `search-aliexpress`, `search-by-synonyms`,
`search-by-image`, `hunt-pricing-anomaly`. Working with a real basket: `export-cart`.

## Skills

**Finding**

- `deep-search` — **the honest search.** Drops bundle cards, opens every plausible
  listing, resolves the price of the SKU you actually want and its delivery promise
  to Israel, ranks on those, and exports the findings. Composes the next five.
- `search-aliexpress` — search from an IL buyer's view (ship-to IL, preferred
  locale). Choice is the default filter; free-shipping / 4★ / ship-from (IL/CN/TR)
  compose on top. Card prices are indicative only.
- `exclude-bundles` — drop "Bundle deals" cards (they link to `BundleDeals2` and show
  a component's price) and account for each drop. Choice does not remove them.
- `true-price` — click through every SKU on a listing. Reports the matching SKU's
  price against the card price, flagging cards anchored on a cheaper variant.
- `fast-delivery-il` — keep listings whose delivery promise to IL is within N days
  (default 9), read per SKU from the listing and the Fast-delivery badge. There is no
  search filter for it, and Choice is not a proxy for it.
- `export-findings` — write a run into the working repo as full JSON, a token-lean
  brief for the next agent, and a Markdown + PDF report.
- `search-by-synonyms` — products hide under many names. Rotates keyword mutations
  (plain / trade / function / CN-marketplace-literal / material) over
  `search-aliexpress`, dedupes by item id, then filters hard on one defining spec.
- `search-by-image` — reverse-image search via AliExpress's own visual search, for
  items keyword search can't reach (industrial parts, odd shapes).
- `free-shipping-only` — thin preset forcing the server-side free-shipping-to-IL
  filter, and verifying it applied.
- `hunt-pricing-anomaly` — on a multi-variant listing, find where price doesn't scale
  with volume or quantity. Computes ₪-per-litre per size and reads bulk tiers.

**Userscripts**

- `install-userscripts` — install the AliExpress userscripts listed in
  [`reference/userscripts.json`](reference/userscripts.json) (Hide Combo Deals by
  default, locale guard on offer) into Tampermonkey, and prove each one is running
  via the version it stamps on the page (`<html data-us-…>`).
- `update-userscripts` — compare each installed version against the published
  `@version`, update the outdated ones through Tampermonkey's update page, and
  verify the new version is the one running.

**Evaluating**

- `ship-options-il` — opens the delivery panel and reads *every* lane to Israel:
  carrier, cost, lead time, tracking. Computes the cost of time (₪ per day saved) and
  recommends one. The collapsed shipping row is not the menu.
- `check-il-compatibility` — will it actually work here? Type H sockets, 230 V / 50 Hz,
  dual-voltage vs 110 V-only, plug variants, restricted-import categories.
- `il-reviews-show` — filter a listing's reviews to Israeli buyers only. Confirms the
  item genuinely ships here and how long it really took.
- `fetch-listing` — one listing → structured record with landed cost, VAT band and
  seller trust signals.

**Tax position**

- `find-under-75` — hunt for items that land tax-free: item ≤ $70, free shipping to
  IL, verified landed cost < $75. Reports CLEAR / TIGHT / OVER with the FX-break rate.
- `cart-vat-nudge` — running cart total against the $75 line, with the cliff penalty
  and mitigation when it's crossed.
- `cart-total` — calculate / show the cart total: every line (SKU, qty, unit price,
  ticked, seller, shipping) plus the Summary block as rendered and the $75 position.
  Read-only; the payable figure comes from `open-checkout`.
- `export-cart` — read the live signed-in cart and write it out as **JSON, CSV and
  Markdown** (`--format all`). Feeds `cart-vat-nudge` directly. Does not mutate the
  cart. Files land in the user-data root, not the repo.

**Buying** — the write path, see [below](#write-actions)

- `add-to-cart` — add one listing, one SKU, one quantity to the real cart, then prove
  it landed by **diffing the cart** rather than trusting the success toast. Tier 2:
  reversible, no money.
- `edit-cart` — **remove from cart**, change a line's quantity, or tick/untick lines for
  checkout, each proven by a cart diff. Tier 2; confirms before touching lines you
  did not name.
- `open-checkout` — open the order-confirmation page and read the *committed* numbers:
  the shipping lane actually selected, coupons that only apply at checkout, and
  whether AliExpress collects Israeli VAT there. Reconciles against the estimate and
  **stops** — nothing is ordered.
- `prepare-cart` — build a clean, verified cart and hand over: you order in the mobile app
  or on another device. Never clicks Pay now; the fallback when an anti-bot check blocks it.
- `buy-now` — place one real order with a human in the loop: a one-line terms summary
  (item, SKU, seller, total with shipping, card, delivery window, VAT position) asked
  as a menu (**Place order** / **Look for other options** / **Cancel**), with the full
  terms sheet only for unusual orders (over $75, credit used, tax collected, partial
  cart, several lines). Choosing Place order, or a clear "go ahead", is the approval. The total is re-read before the click and
  re-presented if it moved. Never touches a payment credential, an OTP or 3-D Secure.
  Tier 3. Its last step runs `record-order`.
- `record-order` — read a placed order (ref number or "latest") from the Orders list and
  Details page and upsert one JSON line per `order_ref` into your purchase log. Tier 1,
  read-only on the site. The log lives in your user-data overlay, never in this repo:
  `orders_log` in `<overlay>/aliexpress-israel-skills/config.json`, else
  `$CLAUDE_USER_DATA/aliexpress-israel-skills/orders.jsonl`, else
  `~/.claude-user-data/aliexpress-israel-skills/orders.jsonl`. Point `orders_log` at a
  private repo if you want the log versioned.

**Locale**

- `set-locale` — set the standing language/currency preference (EN/USD default;
  EN/ILS, HE/USD, HE/ILS). Picker or cookie route, verified by what renders. Ships
  `scripts/locale-guard.user.js`, a userscript that undoes the site's drift.
- `update-locale` — check/correct the live locale at the start of a task, or switch
  for one task and restore.

**Maintenance**

- `selector-verification` — probe the live DOM against every selector in
  `reference/selectors.md` and report what still works. Uses a fixed fixture query
  (`USB-C cable`) so a change in the result means a change in the site. Admin skill;
  not for shopping.

## Write actions

The read-only rule that governed v1.0–v1.5 is replaced by a ladder graduated on
consequence. Full text in [`reference/browser.md`](reference/browser.md).

| Tier | Consequence | Skills | Gate |
|---|---|---|---|
| 1 | reads only | everything else, incl. `export-cart`, `open-checkout` and `record-order` | none |
| 2 | reversible, no money | `add-to-cart`, `edit-cart` | act on a clear instruction |
| 3 | **spends money** | `buy-now` | terms presented, turn ended, clear affirmative in a later turn; total re-read before the click |

Three rules apply to tiers 2 and 3 and are the reason they are safe to ship on
unverified selectors:

- **Verify the effect, not the click.** The success toast, the cart badge and an HTTP
  200 have all been observed to lie on this site. `add-to-cart` diffs the cart;
  `buy-now` re-reads the total, and on an unreadable outcome reads the orders page.
- **One click, never a blind retry.** Nothing here is idempotent — a second add is a
  second unit, a second placement is a second order. An unknown outcome is resolved by
  reading state, not by repeating the action.
- **Authorization does not accumulate.** Approval to add is not approval to check out;
  one order confirmed is not the next one confirmed.

`buy-now` takes a menu choice or a plain "go ahead" rather than a typed phrase, so the
safeguard lives in the order of events: the approval must follow the terms in a later turn, the total
is re-read immediately before the click, and if it differs from what was presented the
agent stops and re-presents. One approval is one order.

## Developing on this plugin

Read [`CLAUDE.md`](CLAUDE.md) first. Two rules matter most:

- **Element references, never coordinates.** Locate semantically, act on the ref. On
  2026-09-03 a coordinate replayed against a differently-sized viewport turned an
  "Add to cart" click into a "Buy now" click and opened the order flow, on an
  unchanged page. The governing doctrine lives in `Claude-Site-Skill-Builder-Plugin`.
- **Validate live, then propagate.** Skills are developed by driving the real
  signed-in Chrome session and capturing what is actually there; a selector stays `U`
  until a live run promotes it to `V <date>`.

Method, test fixtures and the current open defects:
[`docs/admin/development-notes.md`](docs/admin/development-notes.md).

## Shared references

Loaded on demand, so the cost is paid once rather than duplicated in every skill:

- [`reference/browser.md`](reference/browser.md) — route order (Chrome → gateway
  Playwright → headless → fetch), tool mapping, the locale (preference + ship-to-IL)
  handshake, and the standing rules (no dialogs, no hashed selectors, captcha is a
  stop).
- [`reference/israel-tax.md`](reference/israel-tax.md) — the bands, the FOB/CIF
  distinction, the cliff arithmetic, the FX rule.
- [`reference/selectors.md`](reference/selectors.md) — every DOM selector with a
  verification status. `V` = verified live, `U` = candidate, capture before trusting.

## The $75 de-minimis, in one line

Goods value ≤ $75 → tax-free. Above it, ~18% VAT applies to the **entire** order, so
crossing the line by a couple of dollars can add ~$14+. It is **per shipment, not per
item** — three qualifying $60 items in one order is $180 of goods and fully taxable.

Thresholds and the VAT rate change; the skills tell you to verify at runtime rather
than trusting a baked-in number.

## Why reading the cart needed its own skill

The AliExpress cart is neither in the page HTML nor fetched by `fetch`/XHR — it
arrives via **JSONP script injection** from one signed endpoint
(`mtop.aliexpress.trade.cart.render`). Scraping cart markup returns nothing, and the
network panel shows no API call for it. `export-cart` reads the already-parsed
payload out of page state instead, which needs no signing at all. Protocol notes,
the signing algorithm and failure triage are in
[`skills/export-cart/reference.md`](skills/export-cart/reference.md); the full
reverse-engineering write-up lives in the private `Aliexpress-Cart-Analysis` repo.

## Known gaps

> **Resolved 2026-09-04.** `add-to-cart` and the whole cart-mutation path now work.
> The 2026-09-03 failure was never a selector problem: `computer` `ref` clicks resolve
> through a screenshot coordinate space (1425×712) that does not match the page CSS
> viewport (2133×1003), so they landed on unrelated text and fired zero requests.
> Acting with `element.click()` fires 17 and the item lands. Add, quantity ±, per-line
> delete, multi-line cart and checkout are all verified live — see the 2026-09-04 row
> in [`reference/selectors.md`](reference/selectors.md).

- **`fetch-listing` Route B is unverified.** `scripts/ali-fetch/ali-fetch.mjs` (Puppeteer
  scraper) came over from the israel-shopping plugin on 2026-11-20; last known run
  2026-04-25. `fetch-listing-api` (official Affiliate API, needs app keys) came with it.
  Route A (Chrome) remains the default.
- **Delivery-panel and spec-table selectors are still uncaptured** (`U` in
  `reference/selectors.md`). The 2026-09-01 verification run covered the search page
  only; the product page has not been probed. `ship-options-il` and
  `check-il-compatibility` carry text-anchored fallbacks until it is.
- **Locale drift.** AliExpress periodically puts an Israeli account back to HE/ILS.
  `set-locale`/`update-locale` correct it by cookie (verified both directions,
  2026-10-26), and `scripts/locale-guard.user.js` does it automatically in a browser
  with a userscript manager. Whether the picker's Save writes an account-level
  preference is not yet established.
- **Seller-group and select-all checkboxes are located but never exercised.** All
  three checkbox scopes share `aria-label="unselect product"`; only the per-line one
  has been clicked. `div.cart-header-delete-btn` (batch delete) is likewise mapped but
  undriven, and its confirmation modal may differ from the single-line one.
- **`buy-now` has been walked to completion once** (2026-11-23: single-item Buy now
  path, saved card, no captcha or 3-D Secure, order confirmed by the user). The cart
  path (`source=cart`) and a 3-D Secure / captcha interruption have not yet been
  completed live.
- **No local-retailer price comparison.** Deliberate — "is this cheaper than buying
  it in Israel" lives in the separate `israel-shopping` collection alongside the Zap
  comparison skills.

## Relationship to other plugins

- `Aliexpress-Shopper` is a slimmer, browser-extension-driven approach
  (Claude-in-Chrome + userscripts). This plugin is the Israel-context counterpart
  with the tax and logistics reasoning built in.
- These skills originated inside a broader `israel-shopping` collection and were
  extracted so the AliExpress work stands alone.

## Installation

```bash
claude plugins install aliexpress-israel-skills@danielrosehill
```

## Complementary plugins

- [`aliexpress-shopper`](https://github.com/danielrosehill/Aliexpress-Shopper): Browser-driven AliExpress shopping assistant for Claude in Chrome

## License

MIT © Daniel Rosehill

## History

- 2026-11-20: absorbed the AliExpress parts of the `israel-shopping` plugin
  (danielrosehill/Claude-Israel-Shopping-Plugin): the Puppeteer scraper
  (`scripts/ali-fetch/`), the `fetch-listing-api` skill (official Affiliate API) and the
  2026-04 UI/cookie research notes (`docs/research/`). Its duplicate `search-aliexpress`,
  `fetch-listing`, `free-shipping-only`, `il-reviews-show` and `exclude-combo-deals`
  were removed there in favour of this plugin's versions. `israel-shopping` keeps
  `compare-to-local` and calls this plugin from its `find-product` skill.
