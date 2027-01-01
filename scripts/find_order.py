#!/usr/bin/env python3
"""Search the order log for something the user thinks they ordered. Standard library only.

  find_order.py "dremel wrench" [spanner collet ...] [--since YYYY-MM-DD]

Put other names for the thing in the query too. An item matches if any word is in its title, variant or
purpose; results are ranked by how many words match, so read them: "wrench rack" is not a wrench.
The log is "orders_log" in <overlay>/aliexpress-israel-skills/config.json, else orders.jsonl beside it.
No match here is not proof: an order placed on the phone may not be logged yet.
"""
import argparse, json, pathlib, re

from order_window import config, overlay


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("words", nargs="+"); a.add_argument("--since", default="")
    o = a.parse_args()
    words = {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"\w+", " ".join(o.words).lower())}
    log = pathlib.Path(config().get("orders_log") or overlay() / "orders.jsonl").expanduser()
    rows = [json.loads(l) for l in log.read_text().splitlines() if l.strip()] if log.exists() else []
    hits = []
    for d in rows:
        if (d.get("placed_date") or "") < o.since:
            continue
        for i in d.get("items", []):
            text = " ".join(str(i.get(k) or "") for k in ("title", "title_he", "sku", "purpose")).lower()
            found = sorted(w for w in words if w in text)
            if found:
                hits.append({"matched": found, "placed": d.get("placed_date"), "status": d.get("status"), "order_ref": d.get("order_ref"),
                             "marketplace": d.get("marketplace"), "title": (i.get("title") or "")[:110], "sku": i.get("sku"), "qty": i.get("qty"), "url": i.get("url")})
    hits.sort(key=lambda h: h["placed"] or "", reverse=True)
    hits.sort(key=lambda h: -len(h["matched"]))
    print(json.dumps({"log": str(log), "orders_read": len(rows), "newest_order": max((d.get("placed_date") or "" for d in rows), default=None), "hits": hits[:15]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
