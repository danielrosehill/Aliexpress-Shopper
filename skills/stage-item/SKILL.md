---
name: stage-item
description: Find exactly the thing the user describes on AliExpress, Choice first, put it in the cart with a priority, and say in one line where the cart stands, so the want is out of their head until the daily order. Use on "I'm looking for exactly this type of anchor, add it", "add this to the daily order", "put it in the cart and forget about it", or a list of small things to add.
---

# Stage an item

For small wants that come up during the day. The user should be able to say it once and forget it. Nothing is ordered here.

## Steps

1. Pin down what would make the wrong one useless: size, thread, tape width, fitting. Ask only if a guess would not fit. If the user gives a model number that contradicts the description (TZe-231 is 12 mm, and they said 24 mm), go by the description and say so.
2. Check it isn't already coming: `was-it-ordered`, steps 2 to 4.
3. `deep-search`, Choice first. Choice is preferred even when it costs more, because AliExpress consolidates those parcels itself. Use another seller only when no acceptable Choice listing exists, and name its separate shipping fee.
4. Several variants of one thing (five tape colours): look for one listing that has them all before mixing sellers.
5. `add-to-cart`: exact variant, one click per line, then read the cart back.
6. Record each line in `staged` with its priority (`close-daily-order`).
7. Reply in two lines: what was added with its price, and where the cart stands (goods total, room left under $75, next cutoff).

Don't suggest filler to reach free shipping, and don't offer checkout. If the cutoff has passed, `close-daily-order` says what to ask.

The cart follows the account, so the user can add things on the phone at the same time. Read it live every time.
