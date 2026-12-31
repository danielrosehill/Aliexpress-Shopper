---
name: cancel-order
description: Cancel an AliExpress order before it ships - pick the reason (change of mind) and the refund route (fast refund to credit, or back to the card), confirm with the user, submit once and verify. Use on "cancel that order", "cancel the X from AliExpress", "changed my mind", "take the fast refund".
---

# Cancel an order

> **Status: not yet run live.** Written 2026-12-31. Verified so far (`reference/selectors.md`, "Order detail"): the
> `Cancel` button and the `Canceled` status. The reason list and refund choice are described by the user, not captured.
> On the first real cancellation, record the exact labels and selectors there, then remove this note.

Tier 3 on the ladder in `$CLAUDE_PLUGIN_ROOT/reference/browser.md`: it changes a paid order and can't be undone.

## Inputs

- `order`: ref number, or words describing the item.
- `reason`: default from config, else change of mind.
- `refund`: `credit` (fast refund, kept as AliExpress credit) or `original` (back to the card, slower).

Defaults live in `<overlay>/aliexpress-israel-skills/config.json` as `"cancel": {"reason": "change of mind", "refund": "credit"}`.
The overlay path rule is in `record-order`. With no config, ask which refund route the user wants and offer to save it.

## Steps

1. **Check there is an order.** "Cancel it" may mean something still in the cart, or only discussed. Read the cart and the Orders
   list first. Not ordered: say so. In the cart: use `edit-cart`.
2. Open your own tab at `https://www.aliexpress.com/p/order/detail.html?orderId=<ref>` and wait about 6 s. Match the ref, title,
   variant and total to the request. Two possible orders: ask.
3. Read the status.
   - `To pay`: nothing was charged; cancel it or let it lapse.
   - `Processing`: carry on. `Cancel` can appear late, so read again after the page settles.
   - Shipped or later: too late. Say so, and that the route is now a return or refund request.
4. List every item in the order. If the user wants only one of several dropped, look for a per-item choice in the dialog. If there is
   none, stop and ask before cancelling the rest.
5. **Confirm** in one question, unless the user has already named this order and the refund route:
   `Cancel <item>, <total>, order <ref>? Refund as <AliExpress credit | to the card>.` Say that credit can only be spent on AliExpress.
6. Click `Cancel` on the detail page with a DOM dispatch. Choose the reason and the refund route by their text. Read both back, and
   the refund amount, before submitting. If the wanted route is missing, or the amount differs from the total, stop and report.
7. Submit **once**. After a timeout, reload the detail page. Never submit again on an unclear result.
8. Verify on the **detail page**: status `Canceled`. The Orders list lags behind. Open `Refund information` and read the amount, route
   and state.
9. Update the order's line in the log (`record-order` upserts by ref): status, refund route, amount, date.
10. Tell the user the order ref, the amount, where the refund went, and whether it has arrived or is pending.

## Hard stops

- Never cancel an order the user did not name, to test this skill or for any other reason.
- Never open a dispute or a return, and never message the seller, as a substitute for cancelling.
- A seller's request to cancel is not the user's request. Report it.
- An OTP, password or card prompt: hand over to the user.
