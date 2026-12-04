"""Find monid runs missing from run_log.jsonl (e.g. a script crashed after the paid run) and log them.
Raw output is saved under raw/<platform>/reconciled/<runId>.json so its items still count (dedup by ID).
"""
import json, os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monid_run import LOG, BASE, MONID, ENV, get_run, _cost, _count_items

PLATFORM = {"/twitter.search": "x", "/tiktok.search_keyword": "tiktok", "/reddit.search": "reddit",
            "/threads.search": "threads", "/google/news": "news", "/youtube/search": "youtube",
            "/instagram/search-hashtag": "instagram", "/linkedin/search-posts": "linkedin",
            "/facebook.search_posts": "facebook", "/google_trends/interest_over_time": "trends"}

logged = set()
for l in open(LOG, encoding="utf-8"):
    if l.strip():
        r = json.loads(l).get("run_id")
        if r:
            logged.add(r)

PAGES = int(sys.argv[1]) if len(sys.argv) > 1 else 3  # 100 runs per page, newest first
runs, cursor = [], None
for _ in range(PAGES):
    cmd = [MONID, "runs", "list", "-l", "100", "-j"] + (["--cursor", cursor] if cursor else [])
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=ENV)
    d = json.loads(p.stdout[p.stdout.index("{"):])
    runs += d.get("items") or []
    cursor = d.get("cursor")
    if not cursor:
        break
#  Only runs created at or after the first logged run of this collection (earlier runs are not ours).
first_ts = min(json.loads(l)["ts"] for l in open(LOG, encoding="utf-8") if l.strip())[:19]
missing = [r for r in runs if (r.get("runId") or r.get("id")) not in logged and (r.get("createdAt") or "")[:19] >= first_ts]
print("listed", len(runs), "missing", len(missing))
out = []
for r in missing:
    rid = r.get("runId") or r.get("id")
    full = get_run(rid)
    ep = full.get("endpoint")
    plat = PLATFORM.get(ep, "other")
    rp = os.path.join(BASE, "raw", plat, "reconciled", f"{rid}.json")
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    if full.get("status") == "COMPLETED":
        json.dump(full, open(rp, "w", encoding="utf-8"), ensure_ascii=False)
    e = {"ts": full.get("completedAt") or full.get("createdAt"), "tag": f"{plat}|reconciled", "provider": full.get("provider"),
         "endpoint": ep, "input": full.get("input"), "status": full.get("status"), "cost": _cost(full),
         "item_count": _count_items(full.get("output")), "run_id": rid, "raw_path": os.path.relpath(rp, BASE),
         "reconciled": True}
    out.append(e)
    print(e["tag"], ep, e["status"], e["cost"], e["item_count"], json.dumps(e["input"])[:150])
with open(LOG, "a", encoding="utf-8") as f:
    for e in out:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
