"""Recover runs whose polling failed (status null in run_log.jsonl, e.g. RATE_LIMITED on GET /v1/runs).
`monid runs get` is free. Saves the raw output to the logged raw_path and rewrites the log line with the
real status, cost and item count (marked "recovered": true). Also back-fills cost for litescrape runs whose
cost sits under billing.reportedCost (logged as 0 before the runner was fixed).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monid_run import LOG, BASE, get_run, settle, _cost, _count_items, _find_run_id

lines = [json.loads(l) for l in open(LOG, encoding="utf-8") if l.strip()]
fixed = 0
for e in lines:
    if e.get("provider") == "litescrape" and not e.get("cost") and e.get("raw_path"):
        rp = os.path.join(BASE, e["raw_path"])
        if os.path.exists(rp):
            e["cost"] = _cost(json.load(open(rp, encoding="utf-8"))); fixed += 1
    if e.get("status") is not None:
        continue
    rid = e.get("run_id") or _find_run_id({"error": json.loads(e["error"]) if e.get("error", "").startswith("{") else e.get("error")})
    if not rid:
        continue
    res = settle({"runId": rid, "status": "RUNNING"})
    e["run_id"] = rid
    e["status"] = res.get("status")
    e["cost"] = _cost(res)
    e["item_count"] = _count_items(res.get("output"))
    e["recovered"] = True
    if res.get("status") == "COMPLETED" and e.get("raw_path"):
        rp = os.path.join(BASE, e["raw_path"])
        os.makedirs(os.path.dirname(rp), exist_ok=True)
        if not os.path.exists(rp):
            json.dump(res, open(rp, "w", encoding="utf-8"), ensure_ascii=False)
    fixed += 1
    print(e["tag"], e["status"], e["cost"], e["item_count"], flush=True)

tmp = LOG + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    for e in lines:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
os.replace(tmp, LOG)
print("fixed", fixed)
