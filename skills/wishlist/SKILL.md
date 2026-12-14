---
name: wishlist
description: Add AliExpress listings to the signed-in account's wishlist, list it, or remove items from it, verifying each change on the wishlist page. Use on "add this to my AliExpress wishlist", "save it for later on AliExpress", "what's on my wishlist", "remove X from my wishlist". Tier 2 (reversible, no money).
---

# AliExpress wishlist

The account's own wishlist (heart icon), which syncs to the mobile app. Use it for
leads worth keeping that are not cart-worthy yet; good leads go in the cart
(`add-to-cart`). This is not a household or cross-shop wishlist: that belongs to
whatever wishlist tooling the user keeps outside AliExpress.

Tier 2 on the write ladder in `$CLAUDE_PLUGIN_ROOT/reference/browser.md`:
reversible, no money. Act on a clear instruction and verify the effect, not the click.

## Where things are (checked 2026-12-14, Claude-in-Chrome, signed in, EN/USD)

- **Wishlist page:** `https://www.aliexpress.com/p/wish-manage/index.html`.
  Tabs "All items (N)" and "My lists (N)"; an "Edit" toggle for bulk edits; each row
  has its title, price, a "US $x off since on Wishlist" note when the price has
  dropped, and an "Add to cart" button.
- **Rows carry no `/item/` links.** The `a[href*="/item/"]` extraction returns
  nothing here; read rows by title and price text, or open one to get its id.
- **Per-row menu:** a "···" control whose hidden items are
  **"Delete from my wishlist"** and **"Similar items"** (`find` lists them as hidden
  generics until the menu opens).
- **Add:** the heart button beside "Share" on a listing page, showing the item's
  wishlist count (for example "♡ 61"). Before acting on a new page, locate it with
  `find "wishlist heart button next to Share"`. Do not use a coordinate: "Buy now"
  and "Add to cart" sit just above it.

## Add

1. Open the listing and choose the SKU first if the user named one. The wishlist
   stores the listing, not the variant; record the wanted variant in your reply.
2. Read the wishlist's "All items (N)" count.
3. Click the heart once. It toggles: a second click removes the item.
4. **Verify:** reload the wishlist page. The count must be N+1 and the title must be
   in the list. If the heart was already filled, the item was already saved; say so
   and do not click.

## List

Open the wishlist page, scroll until the row count stops rising, and return title,
price and any "off since on Wishlist" drop for each row. "My lists" holds named
lists; read them only if asked.

## Remove

1. Match the row by title. If more than one row matches, stop and ask.
2. Open that row's "···" menu, choose "Delete from my wishlist", and accept any
   confirmation the site shows in-page. Never trigger a browser `confirm()`.
3. **Verify:** reload. The count must be N-1 and the title gone. Removing one item at
   a time keeps a wrong match to a single item.

## Output

```
Wishlist: added <title> (item <id>; wanted variant: <sku or n/a>)
Now <N> items. Verified on the wishlist page after a reload.
```

## Out of scope

- Cart changes (`add-to-cart`, `edit-cart`), ordering (`buy-now`).
- Price-drop alerts (`price-watch` style tooling, if the user has it).
