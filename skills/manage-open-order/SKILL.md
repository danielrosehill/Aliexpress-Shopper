---
name: manage-open-order
description: Build up an AliExpress cart over time and decide when to close it - reach the Choice free-shipping minimum, consolidate, stay under Israel's $75 VAT line, hold for parts still being looked for, or release now. Use on "should I order now or wait", "keep the cart open", "add it to the next order", "close out this order", "where does the cart stand", "is it worth ordering yet".
---

# Manage the open order

The cart is the open order. This skill decides **hold** or **close**. It never pays: closing hands over to `open-checkout` and `buy-now`.

**Daily cutoff.** Items are staged in the cart until the user's daily cutoff, then `close-daily-order` makes one order from the top priorities. A **Close** verdict before the cutoff means "goes in today's order", not "check out now", unless the user says it is urgent. Check with `scripts/order_window.py status`.

## The two lines

| Line | Rule | Read it from |
|---|---|---|
| Choice free shipping | At or above the minimum, Choice items ship free | The listing or cart. Seen 2026-12-31: `Free pick-up over US $12.00` |
| Israel VAT | Goods over $75 are taxed on the whole order, not just the excess | `reference/israel-tax.md`. Plan for $70 at most |

Only Choice lines ("Shipped by AliExpress") count towards the Choice minimum. Every other seller charges its own shipping.

## State

`<overlay>/aliexpress-israel-skills/open-order.json` (path rule in `record-order`; never in this repo):

```json
{"opened": "2026-12-31", "hold": false, "close_by": null,
 "wanted": [{"what": "3/8 inch wrench", "why": "Dremel collet nut", "status": "looking", "needed_by": null, "blocks_close": false}]}
```

- `wanted`: things still being looked for, not in the cart yet. `status` is `looking`, `found` or `dropped`.
- `blocks_close`: true only when the user said to wait for it.
- `staged`: priority of lines already in the cart; format in `close-daily-order`.
- The live cart is the truth for what is in it. Don't copy it here.

## Suggesting an order

The cart is holding for dispatch, so the answer is a suggestion, not a checkout. Say what is in it, the goods total against $12 and $75, which lines you would send (by priority, about $30 to $50), and offer the choice: "This is a good order now. Send it, or wait for today's cutoff at <time>?" Before the cutoff, recommend waiting unless something is urgent or nearly sold out.

## Steps

1. Read the cart (`cart-total`) and `open-order.json`. Split the ticked lines into Choice and other. Note stock warnings and sale end times.
2. Update `wanted` from what the user just said: new things, found things, dropped things.
3. Decide, first match wins:

| Situation | Verdict |
|---|---|
| The user said close, or send it | **Close** |
| The user said hold, or a `blocks_close` item is still `looking` | **Hold**, and name what it is waiting for |
| Goods over $75 | **Split** into orders under the line; the most urgent goes first |
| Goods $60 to $75 | **Close**: little room left |
| Something is needed soon, nearly sold out, or its price is about to rise | **Close** if the minimum is met; otherwise compare the shipping fee with the cost of waiting |
| Choice minimum met, nothing in `wanted` | **Close** |
| Choice minimum met, things still in `wanted` | **Ask**: close now, or keep it open for them |
| Below the Choice minimum | **Hold**, and say how much is missing |

4. When below the minimum, fill the gap from `wanted` first, then from the user's own shopping lists. Never suggest filler that costs more than the
   shipping it saves.
5. Reply in three lines: the verdict and why; goods total, distance to each line; what is still being looked for.
6. On close, hand over to `close-daily-order`. For an urgent order, run `open-checkout`, then `buy-now`, which asks for approval. Once the order is paid, reset `open-order.json` and carry over any `wanted`
   items still `looking`.

## Notes

- Compare the discounted goods total with $75, without shipping.
- Several orders placed close together can be added up by customs. Splitting usually works; don't promise it.
- A cart does not hold stock or price. Say so when recommending a hold on something nearly sold out.
- Custom-made and `Buy now` items bypass the cart and never count towards the minimum.
