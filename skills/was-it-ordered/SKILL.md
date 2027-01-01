---
name: was-it-ordered
description: Check whether something the user wanted was already ordered on AliExpress or is already in the cart, and if it was neither, add it to the current cart. Use on "did we order the wrench", "I can't remember if we added X yesterday", "was X in yesterday's order", "if we didn't order it, add it".
---

# Was it ordered?

Ends in one of three answers: **ordered** (when, which order, status), **in the cart** (not ordered yet), or **neither**, in which case it goes into the cart. It never orders or pays.

## Steps

1. Say what the thing is, with its other names (wrench, spanner; size in mm and inches). Sellers' titles rarely use the user's word.
2. Order log: `$CLAUDE_PLUGIN_ROOT/scripts/find_order.py <all the names>`. Read each hit. A rack *for* wrenches matches "wrench" and is not a wrench.
3. Live orders, always, because orders placed on the phone may not be logged: open `https://www.aliexpress.com/p/order/index.html`, scroll and press "View orders" until the dates pass the day in question, and read the text of each `.order-item`. The first load shows only 10. Check `Canceled` too: a cancelled order means it was **not** ordered.
4. Live cart (`export-cart`), since it may be staged already.
5. Answer:

| Found | Do |
|---|---|
| Ordered, active | Give the date, reference, status and expected delivery. Don't add another |
| Something close, but not the same | Say what it is and why it isn't the same, then treat as not found |
| In the cart | Say so, with quantity and price. Don't add another |
| Neither | If earlier research named a pick, use it: re-read the price and variant, then `add-to-cart`. Otherwise `stage-item` |

6. Say what was checked: how many orders, back to which date. Update `wanted` and `staged` in `open-order.json`.

If a click to add was interrupted, read the cart before clicking again. A second click adds a second unit.

First run 2027-01-01: 68 orders read, back to 15 December. The log and the live list agreed that the wrench had not been ordered; only racks for wrenches and a different, adjustable one had.
