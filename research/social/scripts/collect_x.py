"""Collect X posts per brand x period via anyapi /twitter.search (Latest), paginating with nextCursor.

python collect_x.py [--cap 25] [--brands rmhc,sickkids] [--periods 2026-Q3] [--slice month|week]
State (pages, exhausted, earliest createdUtc) is written to research/social/state/x_state.json.
--slice splits the period window into calendar months/weeks; each slice paginates on its own (depth pass).
"""
import argparse, json, os, sys, datetime
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brands import BRAND_IDS, PERIODS, x_queries, UTC
from monid_run import run, BudgetExceeded, BASE

RAW = os.path.join(BASE, "raw", "x")
STATE = os.path.join(BASE, "state", "x_state.json")
os.makedirs(RAW, exist_ok=True); os.makedirs(os.path.dirname(STATE), exist_ok=True)


def slices(pid, mode):
    s, e = PERIODS[pid]
    if not mode:
        return [("all", s, e)]
    out, cur = [], s
    while cur < e:
        if mode == "month":
            nxt = (cur.replace(day=1) + datetime.timedelta(days=32)).replace(day=1)
        else:
            nxt = cur + datetime.timedelta(days=7)
        nxt = min(nxt, e)
        out.append((cur.strftime("%m%d"), cur, nxt)); cur = nxt
    return out


def job(bid, pid, sl_name, s, e, qi, q, cap):
    key = f"{bid}|{pid}|{sl_name}|q{qi}"
    seen, cursor, pages, exhausted, earliest, stop = set(), None, 0, False, None, ""
    route = None
    for page in range(1, cap + 1):
        body = {"query": q, "queryType": "Latest"}
        if cursor:
            body["cursor"] = cursor
        if route:
            body["route"] = route
        sfx = "" if sl_name == "all" else f"_{sl_name}"
        rp = os.path.join(RAW, f"{bid}_{pid}{sfx}_q{qi}_{page:02d}.json")
        try:
            res = run("anyapi", "/twitter.search", body=body, raw_path=rp, tag=f"x|{key}|p{page}", max_cost=0.003)
        except BudgetExceeded as ex:
            stop = "budget: " + str(ex); break
        pages = page
        if res.get("status") != "COMPLETED":
            stop = f"status {res.get('status')}"; break
        data = (res.get("output") or {}).get("data") or {}
        items = data.get("items") or []
        if page == 1 and not items and not route:
            # re-try empty first page on a second route before logging zero
            route = "giraffe"
            rp2 = rp.replace(".json", "_giraffe.json")
            body2 = dict(body, route="giraffe")
            res = run("anyapi", "/twitter.search", body=body2, raw_path=rp2, tag=f"x|{key}|p{page}|retry", max_cost=0.003)
            data = (res.get("output") or {}).get("data") or {}
            items = data.get("items") or []
        new = [it for it in items if it.get("id") not in seen]
        for it in items:
            seen.add(it.get("id"))
            c = it.get("createdUtc")
            if c and (earliest is None or c < earliest):
                earliest = c
        if not items:
            exhausted, stop = True, "empty page"; break
        if not new:
            exhausted, stop = True, "no new ids"; break
        cursor = data.get("nextCursor")
        if not cursor:
            exhausted, stop = True, "no cursor"; break
        # Latest is newest-first: once we pass the window start, there is nothing more inside it
        if earliest and earliest < s.timestamp():
            exhausted, stop = True, "passed window start"; break
    else:
        stop = "page cap"
    return key, {"pages": pages, "exhausted": exhausted, "stop": stop, "unique_ids": len(seen),
                 "earliest_utc": datetime.datetime.fromtimestamp(earliest, UTC).isoformat() if earliest else None,
                 "query": q, "window": [s.isoformat(), e.isoformat()]}


def gapfill(workers, rounds=3, min_gap_h=6):
    """Depth pass: for every slice whose earliest post is more than min_gap_h after the slice start,
    query [slice start, earliest post] again. Pages on X can end with an empty page before the window is
    covered; a fresh query on the uncovered part shows whether posts were missed."""
    from brands import x_queries
    for r in range(1, rounds + 1):
        state = json.load(open(STATE, encoding="utf-8"))
        jobs = []
        for key, st in state.items():
            bid, pid, sl, q = key.split("|")
            if sl == "all" or st.get("gap_done") or not st.get("earliest_utc") or st["stop"] == "page cap" or st.get("unique_ids", 0) == 0:
                continue
            s = datetime.datetime.fromisoformat(st["window"][0]); earliest = datetime.datetime.fromisoformat(st["earliest_utc"])
            st["gap_done"] = True
            if (earliest - s).total_seconds() < min_gap_h * 3600:
                continue
            e = earliest + datetime.timedelta(seconds=1)
            qi = int(q[1:])
            qs = x_queries(bid, int(s.timestamp()), int(e.timestamp()))
            name = f"gap{s.strftime('%m%d%H')}{e.strftime('%m%d%H%M')}"
            jobs.append((bid, pid, name, s, e, qi, qs[qi - 1], 25))
        json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)
        print(f"gapfill round {r}: {len(jobs)} gaps", flush=True)
        if not jobs:
            break
        with ThreadPoolExecutor(workers) as ex:
            for key, st in ex.map(lambda j: job(*j), jobs):
                state[key] = st
                print(key, st["pages"], st["exhausted"], st["stop"], st["unique_ids"], st["earliest_utc"], flush=True)
        json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)


# v1.1 French names added after the main pass. Same construction: geo brands' generic terms get the geo clause.
SUPP = {
    "makeawish": ("gen", ['"Rêves d\'enfants"']),   # generic French words -> geo clause + case-sensitive brand check
    "timscamps": ("spec", ['"Jour des camps"']),      # "Les Camps de la fondation Tim Hortons" is covered by the v1 phrase
    "cmn": ("spec", ['"Réseau Miracle pour les Enfants"']),
}


def supp_jobs(slice_mode):
    from brands import GEO_QUERY_TERMS
    geo = "(" + " OR ".join(GEO_QUERY_TERMS) + ")"
    jobs = []
    for bid, (kind, terms) in SUPP.items():
        for pid in PERIODS:
            for sl_name, s, e in slices(pid, slice_mode):
                tail = f" since_time:{int(s.timestamp())} until_time:{int(e.timestamp())} -filter:retweets"
                q = "(" + " OR ".join(terms) + ")" + (" " + geo if kind == "gen" else "") + tail
                jobs.append((bid, pid, sl_name, s, e, "s1", q, 25))
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gapfill", action="store_true")
    ap.add_argument("--supp", action="store_true", help="run the v1.1 French supplemental queries")
    ap.add_argument("--cap", type=int, default=25)
    ap.add_argument("--brands", default=",".join(BRAND_IDS))
    ap.add_argument("--periods", default=",".join(PERIODS))
    ap.add_argument("--slice", default=None, choices=[None, "month", "week"])
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    if a.gapfill:
        return gapfill(a.workers)
    jobs = supp_jobs(a.slice) if a.supp else []
    if a.supp:
        a.brands = ""
    for bid in (a.brands.split(",") if a.brands else []):
        for pid in a.periods.split(","):
            for sl_name, s, e in slices(pid, a.slice):
                for qi, q in enumerate(x_queries(bid, int(s.timestamp()), int(e.timestamp())), 1):
                    jobs.append((bid, pid, sl_name, s, e, qi, q, a.cap))
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    with ThreadPoolExecutor(a.workers) as ex:
        for key, st in ex.map(lambda j: job(*j), jobs):
            if a.supp:
                st["gap_done"] = True  # supplemental slices are not gap-filled
            state[key] = st
            print(key, st["pages"], st["exhausted"], st["stop"], st["unique_ids"], st["earliest_utc"], flush=True)
            json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
