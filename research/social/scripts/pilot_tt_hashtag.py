"""Pilot: does TikTok's hashtag feed page back to 01 July 2026? python pilot_tt_hashtag.py tag [maxpages]"""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monid_run import run, BASE
h = sys.argv[1]; cap = int(sys.argv[2]) if len(sys.argv) > 2 else 10
start = datetime.datetime(2026, 7, 1, tzinfo=datetime.timezone.utc).timestamp()
seen, cursor, dates = set(), None, []
for p in range(1, cap + 1):
    body = {"hashtag": h, "route": "badger", "limit": 20}
    if cursor: body["cursor"] = cursor
    res = run("anyapi", "/tiktok.hashtag_videos", body=body, raw_path=os.path.join(BASE, "pilot", f"tthash_{h}_{p:02d}.json"), tag=f"pilot|tthash|{h}|p{p}", max_cost=0.002)
    data = (res.get("output") or {}).get("data") or {}
    vids = data.get("videos") or data.get("items") or []
    new = [v for v in vids if v.get("id") not in seen]
    for v in new:
        seen.add(v.get("id")); c = v.get("createdUtc") or v.get("createTime")
        if c: dates.append(int(c))
    cursor = data.get("nextCursor")
    f = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date()
    print(p, res.get("status"), len(vids), "new", len(new), "range", (f(min(dates)), f(max(dates))) if dates else None, "inQ3Q4", sum(d >= start for d in dates), flush=True)
    if not vids or not new or not cursor: print("stop", "empty" if not vids else "no new" if not new else "no cursor"); break
