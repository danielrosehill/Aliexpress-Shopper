// Try ONE promo code on the AliExpress confirm page (/p/trade/confirm.html).
// Evaluate this file once per page load; it defines window.aeTryPromo.
// Then call, in separate evaluations: await window.aeTryPromo('CODE')
// Clicks only the element whose text is exactly "Apply". Never touches "Pay now".
// Returns only the order summary: no address, no payment details.
// Live 2026-12-20 (EN/USD, ship-to IL): `rejected` and `live-but-below-minimum` seen with this
// file; `applied` seen with the draft it was cleaned up from.
window.aeTryPromo = async (code) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  if (!/\/p\/trade\/confirm/.test(location.pathname)) return { code, status: 'wrong-page' };
  const read = () => {
    const t = document.body.innerText;
    const i = t.lastIndexOf('Summary');
    const s = t.slice(i, i + 800).split('Pay now')[0];
    const pick = re => (s.match(re) || [])[1] || null;
    return {
      subtotal: pick(/Subtotal\s+(\S+ ?\$?[\d.,]+)/),
      saved: pick(/Saved\s+(-\S+ ?\$?[\d.,]+)/),
      total: pick(/Total\s+(\S+ ?\$?[\d.,]+)\s*$/) || pick(/\nTotal\s+(\S+ ?\$?[\d.,]+)/),
      text: s,
    };
  };
  const before = read();
  let input = document.querySelector('input.pl-promoCode-input');
  if (!input) {
    const open = [...document.querySelectorAll('.pl-summary__item-content *')]
      .filter(e => !e.children.length && e.textContent.trim() === 'Enter');
    if (open.length !== 1) return { code, status: 'no-promo-row' };
    open[0].click();
    await sleep(2000);
    input = document.querySelector('input.pl-promoCode-input');
    if (!input) return { code, status: 'no-input' };
  }
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, code);
  input.dispatchEvent(new Event('input', { bubbles: true }));
  input.dispatchEvent(new Event('change', { bubbles: true }));
  await sleep(500);
  let box = input, apply = null;
  for (let k = 0; k < 5 && !apply; k++) {
    box = box.parentElement;
    if (!box) break;
    apply = [...box.querySelectorAll('button,[role="button"],div,span')]
      .find(e => e.textContent.trim() === 'Apply');
  }
  if (!apply) return { code, status: 'no-apply-button' };
  apply.click();
  await sleep(4500);
  const after = read();
  const status = /below the minimum/i.test(after.text) ? 'live-but-below-minimum'
    : /can.t be applied|incorrect, inactive/i.test(after.text) ? 'rejected'
    : after.total && after.total !== before.total ? 'applied' : 'unknown';
  return { code, status, before: before.total, total: after.total, saved: after.saved };
};
'ready';
