"""Reddit depth for brand-periods capped on anyapi (~500-post limit): scrapecreators /reddit/search, sort new.
Results arrive as a download link (Monid file store); the JSON is saved to raw/reddit/sc_files/.
python collect_reddit_sc.py <brand_id> [cap]"""
import json, os, sys, datetime, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys_argv = sys.argv[:]; sys.argv = ["x"]
import collect_other as co
from monid_run import run, BASE
from brands import PERIODS, UTC
bid = sys_argv[1]; cap = int(sys_argv[2]) if len(sys_argv) > 2 else 45
q = co.reddit_query(bid)
D = os.path.join(BASE, "raw", "reddit", "sc_files"); os.makedirs(D, exist_ok=True)
after, pages, earliest, seen, stop = None, 0, None, set(), "page cap"
for page in range(1, cap + 1):
    qp = {"query": q, "sort": "new", "timeframe": "year", "filter": "posts"}
    if after:
        qp["after"] = after
    data_path = os.path.join(D, f"{bid}_scq_{page:02d}.data.json")
    if not os.path.exists(data_path):
        r = run("scrapecreators", "/reddit/search", query=qp, raw_path=co.raw("reddit", f"sc_{bid}_scq_{page:02d}.json"),
                tag=f"reddit|{bid}|scrapecreators|p{page}", max_cost=0.003)
        out = r.get("output") or {}
        if isinstance(out.get("posts"), list):  # small results come inline
            json.dump(out, open(data_path, "w", encoding="utf-8"), ensure_ascii=False)
        else:  # large results come as a download link to the Monid file store
            link = (out.get("data") or {}).get("download_link")
            if not link:
                stop = "no data"; break
            with urllib.request.urlopen(link, timeout=60) as resp:
                open(data_path, "wb").write(resp.read())
    d = json.load(open(data_path, encoding="utf-8"))
    pages = page
    ps = d.get("posts") or []
    new = [p for p in ps if p.get("id") not in seen]
    seen.update(p.get("id") for p in ps)
    for p in ps:
        c = p.get("created_utc")
        if c and (earliest is None or c < earliest):
            earliest = c
    if not ps or not new:
        stop = "empty/no new"; break
    if earliest and earliest < PERIODS["2026-Q3"][0].timestamp():
        stop = "reached before 2026-07-01"; break
    after = d.get("after")
    if not after:
        stop = "no cursor"; break
st = {"pages": pages, "stop": stop, "raw": len(seen), "earliest_utc": datetime.datetime.fromtimestamp(earliest, UTC).isoformat() if earliest else None,
      "exhausted": stop == "reached before 2026-07-01", "query": q, "endpoint": "scrapecreators /reddit/search"}
co.save_state("reddit", {f"{bid}|sc": st}); print(bid, st)
