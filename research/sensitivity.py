"""Rerun the build under alternative counting rules and save RMHC's share and rank for each.
Run: python -X utf8 research/sensitivity.py   (writes research/checks.json, then rebuild normally)"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
B = ["sickkids", "rmhc", "makeawish", "timscamps", "khp", "cmn", "unicef"]
VARIANTS = [
    ("base", "All counted sources", {}),
    ("gn", "Google News only for news", {"SOV_NEWS": "gn"}),
    ("core", "Same three searches for every organization", {"SOV_NEWS": "core"}),
    ("earned", "Without organizations' own posts and pages", {"SOV_EARNED": "1"}),
    ("tims", "Counting Holiday Smile Cookie stories", {"SOV_TIMS_SMILE": "1"}),
]
os.makedirs(os.path.join(ROOT, "sens"), exist_ok=True)
out = {}
for key, label, env in VARIANTS:
    rep = os.path.join(ROOT, "sens", f"{key}.report.json")
    e = dict(os.environ, **env, SOV_OUT=os.path.join(ROOT, "sens", f"{key}.json"), SOV_REPORT=rep)
    subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "build_dataset.py")], env=e, check=True, capture_output=True)
    d = json.load(open(rep, encoding="utf-8"))
    for pid in ["2026-Q3", "2026-Q4"]:
        t = d[pid]["totals"]
        T = sum(t.values())
        rank = sorted(B, key=lambda b: -t[b]).index("rmhc") + 1
        news = d[pid]["by_channel"].get("news", {})
        NT = sum(news.values()) or 1
        out.setdefault(pid, []).append(dict(key=key, label=label, share=round(100 * t["rmhc"] / T, 1), rank=rank, newsShare=round(100 * news.get("rmhc", 0) / NT, 1)))
json.dump(out, open(os.path.join(ROOT, "checks.json"), "w", encoding="utf-8"), indent=1)
print(json.dumps(out, indent=1))
