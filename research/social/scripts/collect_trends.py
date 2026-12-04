"""Google Trends interest over time, Canada, via everyinfra (12-month window, sliced client-side to the periods).
Call A = RMHC anchor + 4 brands, call B = RMHC anchor + 2 brands. B is rescaled to A's scale using the anchor."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monid_run import run, BASE

CALLS = {
    "A": ["Ronald McDonald House", "SickKids", "Make-A-Wish", "UNICEF", "Kids Help Phone"],
    "B": ["Ronald McDonald House", "Tims Camps", "Children's Miracle Network"],
    "C": ["Ronald McDonald House", "Make A Wish"],  # check: "Make-A-Wish" (hyphens) was ~0 in 49 of 53 weeks
}
if __name__ == "__main__":
    d = os.path.join(BASE, "raw", "google_trends"); os.makedirs(d, exist_ok=True)
    for k, kws in CALLS.items():
        res = run("everyinfra", "/google_trends/interest_over_time",
                  body={"keywords": kws, "country": "ca", "time_window": "year"},
                  raw_path=os.path.join(d, f"call_{k}.json"), tag=f"trends|{k}", max_cost=0.01)
        print(k, res.get("status"), res.get("cost"), json.dumps(res.get("output"))[:600])
