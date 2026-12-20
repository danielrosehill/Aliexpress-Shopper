# Driving AliExpress in a browser

Shared by every skill in this plugin that touches the site. Read once per session;
individual SKILL.md files link here rather than repeating it.

## Route order — Chrome first, headless last

AliExpress is aggressive about anti-bot heuristics. Ranked by how likely a route is
to complete without a challenge:

| # | Route | Tools | Use for |
|---|-------|-------|---------|
| 0 | **Persistent agent browser** — a long-lived, signed-in Chrome the user can watch and take over remotely, driven through a Playwright MCP attached over CDP | the user's `<profile>__browser_*` tools (same names as Playwright MCP) | **Default when the user has one.** Everything route 1 offers (real profile, sign-in, cookies, residential IP) without taking over the user's own browser window. Pick the profile that holds the user's AliExpress login. After `browser_navigate`, call `browser_snapshot`. |
| 1 | **Claude-in-Chrome** — the user's own visible Chrome, real profile | `mcp__claude-in-chrome__*` | **Default for everything interactive.** Already signed in, real fingerprint, real Israeli residential IP, cookies persist between runs. |
| 2 | Gateway Playwright — headed browser on a remote server you control | the gateway's `playwright__*` tools | Unattended / scheduled runs where no user Chrome is open. Still egresses from the home Israeli residential IP. |
| 3 | Headless / scraper libraries | Puppeteer, `aliexpress-product-scraper`, Apify actors | Batch work only, and only when 1 and 2 are unavailable. Expect challenges and stale prices. |
| 4 | Plain fetch (`WebFetch`, `geo-egress__fetch_*`) | — | Will not work for search results, listings, reviews or cart. All are JS-rendered. Do not start here. |

**Why Chrome is first and not just "a visible browser":** three things this plugin
needs only exist in the user's own profile — a signed-in session (`export-cart`
cannot work without it), an established locale handshake so the locale cookies
are already written, and a browsing history that makes the session look ordinary.
A fresh Playwright profile has none of those and gets challenged sooner.

**Do not silently fall back.** If Chrome is unavailable or the user asks for an
unattended run, say which route you took in the output header. A price read through
route 3 is not the same evidence as a price read through route 1.

### Loading the Chrome tools

They are deferred. Load the set you need in **one** `ToolSearch` call:

```
select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__tabs_create_mcp
```

Add `file_upload` for `search-by-image`, `find` for chip location, `get_page_text`
for review bodies. Call `tabs_context_mcp` first — the user may already have an
AliExpress tab open, in which case ask before navigating it away.

### Tool mapping between routes

| Action | Claude-in-Chrome | Gateway Playwright / persistent agent browser |
|---|---|---|
| Open a URL | `navigate` | `browser_navigate` |
| Run JS in page | `javascript_tool` | `browser_evaluate` |
| Read structure | `read_page` | `browser_snapshot` |
| Click | `find` → ref, then `computer` with `ref` | `browser_find` → `browser_click` |
| Upload a file | `file_upload` | `browser_file_upload` |
| Wait for render | poll via `javascript_tool` | `browser_wait_for` |

The JS snippets in the skill files are written to run unchanged under either
`javascript_tool` or `browser_evaluate`.

## Locale handshake (preference: EN/USD, ship to IL)

Everything price- or shipping-related depends on this. Verify it before reading any
number, and never report prices in a currency the user didn't ask for.

**The default preference is EN/USD, ship to IL.** EN/ILS, HE/USD and HE/ILS are
supported presets (`skills/set-locale`). Run `update-locale` (`mode=check`) at the
start of a task. It corrects drift and says so.

The state lives in two cookies on `.aliexpress.com`:

```
aep_usuc_f   …&site=isr&c_tp=<USD|ILS>&…&region=IL&b_locale=<en_US|iw_IL>&…
xman_us_f    …&x_locale=<en_US|iw_IL>&…&intl_locale=<en_US|iw_IL>
```

Both are `SameSite=None` and **readable and writable from page JS**. The earlier note
here said HttpOnly, and that was wrong (corrected 2026-10-26). Writing those keys and
reloading switches the rendered locale (measured both directions, signed in). The
on-page picker `[aria-label*="country, region or language"]` is the human route. Both
are documented in `skills/set-locale`.

**The hostname does not set the locale.** A signed-in EN/USD account gets English
and `US $` on `he.aliexpress.com` (2026-09-01, again 2026-10-26). The site also drifts
an Israeli account back to Hebrew/ILS from time to time. `scripts/locale-guard.user.js`
undoes that.

Verify by reading what rendered:

```js
({
  switcher: document.querySelector('[class*="ship-to--menuItem"]')?.textContent.trim(), // "EN/USD"
  currencyGlyph: document.body.innerText.match(/₪|US ?\$/)?.[0] ?? null,
  htmlLang: document.documentElement.lang,                                              // "en" | "iw"
})
```

If it doesn't match the preference after one correction, **stop and report**. Don't
convert prices silently.

Use `www.aliexpress.com` for entry URLs. An IL account is redirected to
`he.aliexpress.com/…?gatewayAdapt=glo2isr` anyway, and the cookies, not the host,
decide the language.

## Standing rules

- **Target elements by reference, never by coordinate.** Locate with `find` or
  `read_page filter=interactive`, then act on the returned ref (`computer` takes
  `ref` instead of `coordinate`). Screenshot positions are not handles: on
  2026-09-03 a coordinate read off a 1425×712 screenshot was replayed against a
  1568×783 viewport, and the ~42px drift turned an "Add to cart" click into a "Buy
  now" click — straight into the order flow, on an unchanged page. Full rule in
  `CLAUDE.md` §1 and the durability doctrine it points to.
- **Never trigger `alert` / `confirm` / `prompt`.** A modal dialog blocks the
  extension and kills the session. Dismiss the site's own consent/region modal via
  its close button.
- **Never anchor on hashed class names** (`il_v`, `ip_iq`, `ie_a6`, `-y2023`). They
  rotate per build. Anchor on `aria-label`, role, or a `[class*="prefix--"]`
  substring. See `selectors.md`.
- **Wait for re-render after any filter toggle** — AliExpress re-fetches the result
  set. Poll for the container to mutate rather than using a fixed sleep.
- **Wait for initial hydration too.** Search results build in stages over ~10s. Read
  too early and you get a fraction of the cards and *none* of the filter chips —
  which looks exactly like rotated selectors. Poll until the card count stops rising.
  See the gate in `selectors.md`.
- **A captcha or risk challenge is a stop, not a retry loop.** Report it and hand
  back to the user; retrying from the same session makes it worse.
- **Never return a URL with a query string from `javascript_tool`.** Claude-in-Chrome
  replaces the whole result with `[BLOCKED: Cookie/query string data]` (seen
  2026-11-23 returning `location.href` and card `href`s). Return item ids, paths or
  booleans like `/skuId=123/.test(location.href)`; the tab context line already shows
  the current URL.
- **Read by default; write only where the skill says so.** See the ladder below.

## Write actions — the escalation ladder

Until v1.6.0 this plugin was entirely read-only. It no longer is, so the rule is now
graduated by consequence rather than blanket. A skill may only act at the tier its
own SKILL.md claims.

| Tier | What it does | Skills | Rule |
|---|---|---|---|
| **1 — read** | Reads pages, reviews, cart, prices | everything else, incl. `cart-total` | No gate. Default. |
| **2 — reversible write** | Mutates state the user can undo in one click, no money | `add-to-cart`, `edit-cart`, `find-coupons` | `add-to-cart`: add the pick from a find without asking, then report it. `edit-cart` on lines already there: act on a clear instruction. Verify the effect, not the click. |
| **3 — money** | Places a real order | `buy-now` | Human in the loop: present terms (items, shipping, VAT, payment method, total), end the turn, click only on a clear affirmative in a later user turn, re-read the total just before the click and re-present if it moved. |

`open-checkout` is tier 1 despite its name: it reads the confirmation page and stops.

Rules that hold across tiers 2 and 3:

- **Verify the effect, never the click.** A success toast, a cart badge and an HTTP
  200 are all proxy signals that have been observed to lie here. Re-read the thing
  that was supposed to change — `add-to-cart` diffs the cart, `buy-now` re-reads the
  total and, on an unreadable outcome, the orders page.
- **One click, no blind retry.** Idempotency is not available: a second add is a
  second unit, a second placement is a second order. If the outcome is unknown, go
  and read the state; do not repeat the action.
- **Authorization is per action, and does not accumulate.** Approval to add does not
  approve checkout; approval for one order does not approve the next.
- **Never touch a payment credential, an OTP or a 3-D Secure step.** Hand back.
- **A challenge mid-write is a stop.** Do not re-run the flow from the top — the first
  attempt may already have taken effect.
