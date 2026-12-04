"""Pilot: can Instagram tagged posts be paged back to 01 July 2026? python pilot_ig_tagged.py handle [maxpages]"""
import sys, os, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monid_run import run, BASE
h = sys.argv[1]; cap = int(sys.argv[2]) if len(sys.argv) > 2 else 12
start = datetime.datetime(2026, 7, 1, tzinfo=datetime.timezone.utc).timestamp()
seen, cursor, earliest, q3, q4 = set(), None, None, 0, 0
for p in range(1, cap + 1):
    body = {"handle": h, "route": os.environ.get("ROUTE", "lynx")}
    if cursor: body["cursor"] = cursor
    res = run("anyapi", "/instagram.tagged_posts", body=body, raw_path=os.path.join(BASE, "pilot", f"igtag_{h}_{p:02d}.json"), tag=f"pilot|igtag|{h}|p{p}", max_cost=0.003)
    data = (res.get("output") or {}).get("data") or {}
    posts = data.get("posts") or []
    new = [x for x in posts if x.get("id") not in seen]
    for x in new:
        seen.add(x.get("id")); c = x.get("createdUtc")
        if c:
            earliest = c if earliest is None else min(earliest, c)
            if start <= c < 1759276800 + 0: pass
    cursor = data.get("nextCursor")
    print(p, res.get("status"), len(posts), "new", len(new), "earliest", datetime.datetime.fromtimestamp(earliest, datetime.timezone.utc).date() if earliest else None, flush=True)
    if not posts or not new or not cursor or (earliest and earliest < start): break
