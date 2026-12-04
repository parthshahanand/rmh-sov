"""Bluesky via the free AppView search API (no auth, no Monid cost).
public.api.bsky.app returned HTTP 403 on 2026-12-02; api.bsky.app answered the same call, so it is used.
One query per phrase/hashtag (supersets dropped), per period, server-side since/until. Cursor paging returns
HTTP 403 without auth, so a window with more than 100 hits is split in half recursively until each piece fits.
"""
import json, os, sys, time, urllib.parse, urllib.request, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brands import BRANDS, BRAND_IDS, PERIODS, phrases, _drop_supersets
from monid_run import BASE, LOG, _LOCK

HOST = "https://api.bsky.app/xrpc/app.bsky.feed.searchPosts"
RAW = os.path.join(BASE, "raw", "bluesky"); os.makedirs(RAW, exist_ok=True)
CAP = 20


def slug(s):
    return "".join(c if c.isalnum() else "_" for c in s.lower()).strip("_")[:40]


def terms(bid):
    b = BRANDS[bid]
    ph = phrases(b) + (["Make-A-Wish"] if bid == "makeawish" else [])
    t = [f'"{p}"' if (" " in p or "-" in p or "'" in p) else p for p in _drop_supersets(ph)]
    t += ["#" + h for h in b.get("hashtags", [])]
    return t


def fetch(params):
    url = HOST + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "sov-research-script/1.0", "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503):
                time.sleep(3 * (attempt + 1)); continue
            return e.code, {"error": e.read().decode("utf-8", "replace")[:300]}
        except Exception as e:
            time.sleep(2)
    return 0, {"error": "failed"}


def query_window(bid, t, s, e, depth=0):
    """Fetch one window (limit 100, no cursor: cursor paging returns HTTP 403 without auth).
    If hitsTotal > rows returned, split the window in half and recurse. Returns (rows_seen, calls, complete)."""
    p = {"q": t, "since": s.strftime("%Y-%m-%dT%H:%M:%SZ"), "until": e.strftime("%Y-%m-%dT%H:%M:%SZ"), "limit": 100, "sort": "latest"}
    if t.startswith("#"):  # q="#tag" with since/until returns HTTP 400; q=word + tag=word works
        p["q"] = t[1:]; p["tag"] = t[1:]
    rp = os.path.join(RAW, f"{bid}_{slug(t)}_{s.strftime('%Y%m%dT%H%M')}_{e.strftime('%Y%m%dT%H%M')}.json")
    if os.path.exists(rp):
        d = json.load(open(rp, encoding="utf-8")); code = 200
    else:
        code, d = fetch(p)
        with _LOCK:
            open(LOG, "a", encoding="utf-8").write(json.dumps({
                "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "tag": f"bluesky|{bid}|{t}|{p['since']}..{p['until']}", "provider": "bluesky-public-appview",
                "endpoint": "app.bsky.feed.searchPosts", "input": p, "status": "COMPLETED" if code == 200 else f"HTTP {code}",
                "cost": 0.0, "item_count": len(d.get("posts", [])) if code == 200 else None,
                "raw_path": os.path.relpath(rp, BASE)}, ensure_ascii=False) + "\n")
        if code != 200:
            return 0, 1, False
        json.dump(d, open(rp, "w", encoding="utf-8"), ensure_ascii=False)
        time.sleep(0.25)
    n = len(d.get("posts", []))
    total = d.get("hitsTotal") or 0
    # hitsTotal over-counts slightly, so a page with fewer than 100 rows is taken as the whole window.
    if n < 100 or total <= n or (e - s) <= datetime.timedelta(hours=1):
        return n, 1, (n < 100 or total <= n)
    mid = s + (e - s) / 2
    mid = mid.replace(microsecond=0)
    a = query_window(bid, t, s, mid, depth + 1)
    b = query_window(bid, t, mid, e, depth + 1)
    return a[0] + b[0], 1 + a[1] + b[1], a[2] and b[2]


def main():
    state = {}
    for bid in BRAND_IDS:
        for t in terms(bid):
            for pid, (s, e) in PERIODS.items():
                rows, calls, complete = query_window(bid, t, s, e)
                key = f"{bid}|{t}|{pid}"
                state[key] = {"pages": calls, "raw": rows, "exhausted": complete}
                print(key, state[key], flush=True)
    os.makedirs(os.path.join(BASE, "state"), exist_ok=True)
    json.dump(state, open(os.path.join(BASE, "state", "bluesky_state.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
