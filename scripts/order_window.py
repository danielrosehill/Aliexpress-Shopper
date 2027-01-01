#!/usr/bin/env python3
"""Daily order cutoff and order batching for a staged AliExpress cart. Standard library only.

  order_window.py status [--now ISO]                 JSON: is today's cutoff past, when is the next one,
                                                     and when the last order was placed
  order_window.py plan lines.json [--target N] [--cap N]
                                                     JSON: which cart lines go in this order, which wait

lines.json: [{"item_id", "sku", "title", "line_total", "priority", "needed_by", "added"}]
  line_total  goods price for the whole line, in USD, as read from the live cart
  priority    top | high | medium | low (default medium); needed_by, added: YYYY-MM-DD or null

Config: "order_cutoff" in <overlay>/aliexpress-israel-skills/config.json, where <overlay> is
$CLAUDE_USER_DATA or ~/.claude-user-data. Missing keys use DEFAULTS. A day set to null has no cutoff
(a rest day): staged items wait for the next day that has one. The last order date comes from "orders_log".
"""
import argparse, datetime as dt, json, os, pathlib, sys
from zoneinfo import ZoneInfo

DEFAULTS = {"timezone": "Asia/Jerusalem", "default": "21:00", "days": {}, "target_usd": 50, "cap_usd": 70}
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
RANK = {"top": 0, "high": 1, "medium": 2, "low": 3}


def overlay() -> pathlib.Path:
    return pathlib.Path(os.environ.get("CLAUDE_USER_DATA") or "~/.claude-user-data").expanduser() / "aliexpress-israel-skills"


def config() -> dict:
    p = overlay() / "config.json"
    full = json.loads(p.read_text()) if p.exists() else {}
    return {**DEFAULTS, **full.get("order_cutoff", {}), "orders_log": full.get("orders_log")}


def last_order(c: dict):
    """Newest AliExpress placed_date in the order log, or None."""
    p = pathlib.Path(c.get("orders_log") or overlay() / "orders.jsonl").expanduser()
    if not p.exists():
        return None
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    dates = [r["placed_date"] for r in rows if r.get("placed_date") and "aliexpress" in (r.get("marketplace") or "aliexpress").lower()]
    return max(dates, default=None)


def cutoff(day: dt.date, c: dict):
    hhmm = c["days"].get(DAYS[day.weekday()], c["default"])
    if hhmm is None:
        return None
    h, m = map(int, hhmm.split(":"))
    return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=ZoneInfo(c["timezone"]))


def status(now: dt.datetime, c: dict) -> dict:
    today = cutoff(now.date(), c)
    ahead = (cutoff(now.date() + dt.timedelta(days=i), c) for i in range(8))
    nxt = next((x for x in ahead if x and x > now), None)
    last = last_order(c)
    return {"now": now.isoformat(timespec="minutes"), "day": DAYS[now.weekday()],
            "order_day": today is not None,
            "cutoff_today": today.isoformat(timespec="minutes") if today else None,
            "passed": today is not None and now >= today,
            "next_cutoff": nxt.isoformat(timespec="minutes") if nxt else None,
            "minutes_to_next": int((nxt - now).total_seconds() // 60) if nxt else None,
            "last_order": last,
            "days_since_last_order": (now.date() - dt.date.fromisoformat(last)).days if last else None}


def plan(lines: list, target: float, cap: float) -> dict:
    """Fill by priority until the target is reached. A line may pass the target but never the cap."""
    order = sorted(lines, key=lambda l: (RANK.get(l.get("priority") or "medium", 2),
                                         l.get("needed_by") or "9999", l.get("added") or "9999"))
    take, wait, total = [], [], 0.0
    for l in order:
        v = float(l["line_total"])
        if v > cap:
            wait.append({**l, "why": "over the cap on its own: needs its own decision"})
        elif total >= target:
            wait.append({**l, "why": "target reached"})
        elif total + v > cap:
            wait.append({**l, "why": "would pass the cap"})
        else:
            take.append(l)
            total = round(total + v, 2)
    return {"target_usd": target, "cap_usd": cap, "order_total_usd": total, "order": take, "wait": wait}


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="cmd", required=True)
    st = s.add_parser("status"); st.add_argument("--now")
    pl = s.add_parser("plan"); pl.add_argument("lines")
    pl.add_argument("--target", type=float); pl.add_argument("--cap", type=float)
    o = a.parse_args(); c = config(); tz = ZoneInfo(c["timezone"])
    if o.cmd == "status":
        now = dt.datetime.fromisoformat(o.now) if o.now else dt.datetime.now(tz)
        out = status(now.replace(tzinfo=tz) if now.tzinfo is None else now.astimezone(tz), c)
    else:
        raw = sys.stdin.read() if o.lines == "-" else pathlib.Path(o.lines).read_text()
        out = plan(json.loads(raw), o.target if o.target is not None else c["target_usd"],
                   o.cap if o.cap is not None else c["cap_usd"])
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
