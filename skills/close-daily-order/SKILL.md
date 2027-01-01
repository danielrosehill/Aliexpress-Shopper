---
name: close-daily-order
description: At the daily order cutoff, turn the staged AliExpress cart into one order - rank the cart lines by priority, fill up to a dollar target under Israel's $75 VAT line, leave the rest in the cart for another day. Also answers whether today's cutoff has passed. Use on "close out the day", "let's order these", "take $50 of the top priorities", "build today's order", "has the cutoff passed", "what's in today's batch".
---

# Close the daily order

The cart is the staging area. Items are added through the day as they are decided on, and one order is made from them at the cutoff. The point is fewer, fuller orders, which are easier to track than many tiny ones. Saving the shipping fee is secondary.

Tier 2 on the write ladder (`reference/browser.md`): this skill ticks and unticks cart lines. It never pays. `buy-now` does, after its own approval.

## Cutoff

`$CLAUDE_PLUGIN_ROOT/scripts/order_window.py status` gives `passed`, `next_cutoff` and `minutes_to_next`. Never work it out by hand. The times are the user's, in `<overlay>/aliexpress-israel-skills/config.json` (path rule in `record-order`):

```json
"order_cutoff": {"timezone": "Asia/Jerusalem", "default": "21:00", "days": {"fri": "16:00", "sat": null}, "target_usd": 50, "cap_usd": 70}
```

A day set to `null` has no cutoff (a rest day). `order_day` is then false: stage as usual and name `next_cutoff`.

| When an item is decided on | Do |
|---|---|
| Before the cutoff | Stage it: `add-to-cart`, then record its priority (below). Don't offer checkout. Say when the cutoff is |
| After the cutoff | Stage it, then ask once: "Today's cutoff has passed. Order this on its own now, or hold it for the next one (<next_cutoff>)?" |
| The user says it is urgent or asks to order now | Go straight to `open-checkout`, at any hour |

## Priorities

The live cart is the truth for what is in it, prices and quantities. `open-order.json` (see `manage-open-order`) holds only what the cart can't:

```json
"staged": [{"item_id": "1005…", "sku": "350MLsilver", "what": "soap dispensers", "priority": "high", "needed_by": null, "added": "2027-01-01"}]
```

`priority` is `top`, `high`, `medium` or `low`; take it from what the user said, else `medium`. Match on `item_id` plus `sku`.

## Steps

1. Run `order_window.py status`. If the cutoff is still ahead, say so, and carry on only if the user asked to close now.
2. Read the cart (`export-cart`). Drop `staged` entries no longer in it. Cart lines with no entry count as `medium`; list them as unranked.
3. Write the lines to a temporary JSON file and run `order_window.py plan <file>`, with `--target` if the user gave a figure ("take $50"). `target_usd` is where it stops adding. `cap_usd` is never passed, and leaves room under the $75 line (`reference/israel-tax.md`).
4. Show two short lists, **In this order** and **Waiting**, each with price and reason, and the goods total against $75. Mention any Choice line that would fall under the free-shipping minimum, and any non-Choice line with its own shipping.
5. Apply the user's swaps, then run `plan` again if the total changed.
6. `edit-cart`: tick the lines in the order, untick the rest. Don't remove the waiting lines. Re-read the cart to confirm.
7. `find-coupons`, then `open-checkout`. If its goods total is over $75, stop and go back to step 3.
8. `buy-now` asks for approval and places the order.
9. Once it is placed: `record-order`, remove the ordered entries from `staged`, and re-tick nothing. Waiting lines stay for the next cutoff.

## Notes

- A cart holds neither stock nor price. Call out a waiting line that is nearly sold out or whose sale ends before the next cutoff.
- **Spacing.** Orders placed close together can be added up by customs. The default is no spacing. When the user asks to space orders out, use `days_since_last_order` from `order_window.py status`, and don't promise that it works.
- A good order is about $30 to $50 of goods: enough to be worth a parcel, and well under the VAT line.
- Nothing runs by itself at the cutoff. The user starts this, or schedules it.
