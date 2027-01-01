# Aliexpress-Shopper

![Aliexpress-Shopper banner](./banner.png)

A Claude Code plugin for shopping aliexpress.com **interactively in your own browser**, via [Claude in Chrome](https://www.anthropic.com/news/claude-for-chrome). Bundles two userscripts and a set of skills/commands that drive the live page in your Chrome session — search, read the listing you're on, compare open tabs, apply filters, find similar items, hide combo bundles.

## Scope

This plugin is deliberately **browser-driven and interactive**, not headless or programmatic.

- ✅ You're shopping in Chrome with Claude in Chrome enabled.
- ✅ You want Claude to read what's on the page, click filters, open tabs, summarise listings.
- ✅ Your locale, currency, login state, and recommendations stay yours — Claude works inside your session.
- ❌ Not for headless scraping, programmatic price comparison, or automated bulk extraction.
- 🇮🇱 The core skills below are locale-neutral. Israel-buyer skills (ILS/Hebrew locale, IL delivery promises, IL reviews, the $75 customs de-minimis, cart, checkout and ordering) are a clearly scoped section further down: [Israel buyer skills](#israel-buyer-skills).

## Install

```bash
# Add as a Claude Code plugin
/plugin install danielrosehill/Aliexpress-Shopper
```

Then install the bundled userscripts:

```
/aliexpress-install-userscripts
```

(Or install them manually — see [`userscripts/README.md`](./userscripts/README.md).)

## Commands

| Command | What it does |
|---|---|
| `/aliexpress-search <query>` | Search aliexpress.com in your browser; read back the visible cards. |
| `/aliexpress-read` | Summarise the AliExpress listing in your active tab. |
| `/aliexpress-compare` | Compare every open `/item/` tab side-by-side. |
| `/aliexpress-filter <filters...>` | Toggle Choice / free shipping / 4★+ / ship-from / price range on the current results page. |
| `/aliexpress-similar [url]` | Find similar listings to the active tab (or a pasted URL). |
| `/aliexpress-combos [toggle\|hide\|show]` | Check on or flip the Hide Combo Deals userscript on the active tab. |
| `/aliexpress-install-userscripts` | Walk through Tampermonkey install for the bundled scripts and verify. |

## Skills

| Skill | Trigger |
|---|---|
| `search-aliexpress` | "search aliexpress for X", "find X on aliexpress" |
| `read-current-listing` | "what's on this page", "summarise this listing" |
| `compare-open-tabs` | "compare these tabs", "which of these is better" |
| `apply-filters` | "filter by free shipping", "only choice", "ship from china" |
| `find-similar` | "find similar to this", "alternatives to this" |
| `hide-combo-deals` | "hide combos", "show combos again", "how many combos hidden", "is the combo blocker working" |
| `install-userscripts` | "install the userscripts", "is find similar working" |

## Bundled userscripts

| Script | Effect |
|---|---|
| `aliexpress-find-similar.user.js` | 🔍 Similar button on every product card on search/category pages. |
| `aliexpress-no-combo.user.js` | Hides combo / bundle / Max Combo listings; floating counter + show/hide toggle. |

Upstream homes: [Aliexpress-Find-Similar-Userscript](https://github.com/danielrosehill/Aliexpress-Find-Similar-Userscript) · [AliExpress-No-Combo-Deals](https://github.com/danielrosehill/AliExpress-No-Combo-Deals).

## How it works

Every skill in this plugin operates through the `claude-in-chrome` MCP tools — `tabs_context_mcp`, `navigate`, `read_page`, `find`, `click`. Nothing in this plugin scrapes AliExpress over plain HTTP, signs API requests, or runs a headless browser. If Claude in Chrome isn't connected, the skills won't function.

## Related

- [`Claude-Israel-Shopping-Plugin`](https://github.com/danielrosehill/Claude-Israel-Shopping-Plugin) — IL-context shopping (ILS, Hebrew, IL reviews, landed-cost, Zap) with a programmatic Playwright path.

## Israel buyer skills

Absorbed `aliexpress-israel-skills` (v1.19.0) on 2026-11-29. These skills are built for an **Israel-based buyer**: ship-to Israel in a preferred locale (default EN/USD, with a guard against drift back to HE/ILS), true prices behind anchored and bundle cards, real delivery promises to Israel, and the $75 customs de-minimis. They drive the user's own Chrome via Claude in Chrome. Skills that share a name with a core skill carry an `il-` prefix: `il-search-aliexpress`, `il-install-userscripts`, `il-update-userscripts`.

Read [`CLAUDE.md`](CLAUDE.md) before changing them (element refs and DOM dispatch, never coordinates; validate live; the write ladder). Shared references: [`reference/browser.md`](reference/browser.md), [`reference/israel-tax.md`](reference/israel-tax.md), [`reference/selectors.md`](reference/selectors.md); method and open defects in [`docs/admin/development-notes.md`](docs/admin/development-notes.md). User-data paths (config, orders log) still use the `aliexpress-israel-skills/` folder name, so existing setups keep working.

**Finding**: `deep-search` (honest search: drops bundle cards, resolves true SKU price and IL delivery), `il-search-aliexpress`, `exclude-bundles`, `true-price`, `fast-delivery-il`, `export-findings`, `search-by-synonyms`, `search-by-image` (with a reference image found on the web when there is no photo), `free-shipping-only`, `hunt-pricing-anomaly`.

**Userscripts**: `il-install-userscripts` (registry in `reference/userscripts.json`: Hide Combo Deals, locale guard), `il-update-userscripts`. The core `install-userscripts` installs the two scripts in `userscripts/`.

**Evaluating**: `ship-options-il`, `check-il-compatibility`, `il-reviews-show`, `fetch-listing`, `fetch-listing-api` (official Affiliate API; Puppeteer route in `scripts/ali-fetch/` is unverified).

**Tax position**: `find-under-75`, `cart-vat-nudge`, `cart-total`, `export-cart`.

**Buying** (write ladder: tier 1 read, tier 2 reversible, tier 3 spends money): `manage-open-order` (when to hold the cart open and when to close it), `check-seller-messages` (did the seller confirm the artwork, do the proofs match), `stage-item` (find it, add it, forget it), `was-it-ordered` (check orders and cart; add it if missing, `scripts/find_order.py`), `close-daily-order` (daily cutoff: one order from the top priorities in the cart, `scripts/order_window.py`), `add-to-cart`, `edit-cart`, `wishlist` (add, list, remove), `open-checkout`, `find-coupons` (find promo codes and try them on the real cart), `prepare-cart`, `buy-now`, `send-artwork` (print files for custom items, by order form and seller chat), `record-order`, `cancel-order`. AliExpress Business compared: [`reference/aliexpress-business.md`](reference/aliexpress-business.md).

**Locale**: `set-locale`, `update-locale` (`scripts/locale-guard.user.js`).

**Maintenance**: `selector-verification`.

The locale guard's update URL now points at this repo (`scripts/locale-guard.user.js`); copies installed earlier from the old repo URL keep the same userscript namespace, but re-install once if updates stop arriving.

## Absorbed plugins

Absorbed aliexpress-israel-skills on 2026-11-29. Its old README, plugin.json and `complementary-plugins` skill, plus this plugin's own retired `complementary-plugins` skill, are in `earlier/`.

## License

MIT.
