"""Collect TikTok, Reddit, Threads, News, YouTube, Instagram, LinkedIn, Facebook mentions.

python collect_other.py tiktok|reddit|threads|news|youtube|instagram|linkedin|facebook [--cap N] [--brands ...]
Writes per-platform state to research/social/state/<platform>_state.json.
"""
import argparse, json, os, sys, datetime, email.utils
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brands import BRANDS, BRAND_IDS, PERIODS, UTC, phrases
from monid_run import run, BudgetExceeded, BASE

Q3_START = PERIODS["2026-Q3"][0]
END = PERIODS["2026-Q4"][1]

# Keyword-only platforms (no OR / exact-phrase support): main English + main French name per brand.
# v1.1 (2026-12-02): Make-A-Wish French is "Rêves d'enfants" (Fais-un-Vœu retired ~2018); Tims Camps adds
# "Camps Tim"; CMN adds "Réseau Miracle pour les Enfants". Fais-un-Vœu raw files from v1 stay on disk and are
# classified with the v1.1 phrase list, so they only count if they name the brand another way.
# For geo brands the English name carries "Canada" on relevance-ranked platforms (TikTok, YouTube,
# LinkedIn) so results lean Canadian; the classifier still applies the geo rule to every item.
KW = {
    "rmhc": ["Ronald McDonald House Canada", "Manoir Ronald McDonald"],
    "sickkids": ["SickKids", "Fondation SickKids"],
    "makeawish": ["Make-A-Wish Canada", "Rêves d'enfants"],
    "unicef": ["UNICEF Canada"],
    "timscamps": ["Tims Camps", "Tim Hortons Foundation Camps", "Camps Tim"],
    "khp": ["Kids Help Phone", "Jeunesse, J'écoute"],
    "cmn": ["Children's Miracle Network Canada", "Miracle Treat Day", "Réseau Miracle pour les Enfants"],
}
# Threads has a server-side date window, so geo brands use the generic name + client-side geo rule.
KW_THREADS = dict(KW, rmhc=["Ronald McDonald House", "Manoir Ronald McDonald"],
                  cmn=["Children's Miracle Network", "Miracle Treat Day", "Réseau Miracle pour les Enfants"],
                  makeawish=["Make-A-Wish", "Rêves d'enfants"])


def slug(s):
    return "".join(c if c.isalnum() else "_" for c in s.lower()).strip("_")[:40]


def save_state(platform, state):
    p = os.path.join(BASE, "state", f"{platform}_state.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    old.update(state)
    json.dump(old, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def raw(platform, name):
    d = os.path.join(BASE, "raw", platform); os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)


# ---------- cursor-paged, newest-first platforms (TikTok, Reddit) ----------
def paged_newest(platform, endpoint, bid, term, body0, list_key, cap, cost):
    seen, cursor, pages, earliest, stop, exhausted = set(), None, 0, None, "page cap", False
    for page in range(1, cap + 1):
        body = dict(body0)
        if cursor:
            body["cursor"] = cursor
        rp = raw(platform, f"{bid}_{slug(term)}_{page:02d}.json")
        try:
            res = run("anyapi", endpoint, body=body, raw_path=rp, tag=f"{platform}|{bid}|{term}|p{page}", max_cost=cost)
        except BudgetExceeded as ex:
            stop = "budget"; break
        pages = page
        if res.get("status") != "COMPLETED":
            stop = "status " + str(res.get("status")); break
        data = (res.get("output") or {}).get("data") or {}
        items = data.get(list_key) or []
        new = [i for i in items if i.get("id") not in seen]
        for i in items:
            seen.add(i.get("id"))
            c = i.get("createdUtc")
            if c and (earliest is None or c < earliest):
                earliest = c
        if not items:
            stop = "empty page"; exhausted = True; break
        if not new:
            stop = "no new ids"; exhausted = True; break
        if earliest and earliest < Q3_START.timestamp():
            stop = "reached before 2026-07-01"; exhausted = True; break
        cursor = data.get("nextCursor")
        if not cursor:
            stop = "no cursor"; exhausted = True; break
    return f"{bid}|{term}", {"pages": pages, "exhausted": exhausted, "stop": stop, "raw": len(seen),
                             "earliest_utc": datetime.datetime.fromtimestamp(earliest, UTC).isoformat() if earliest else None}


def do_tiktok(a):
    jobs = [(bid, t) for bid in a.brands for t in KW[bid]]
    st = {}
    with ThreadPoolExecutor(4) as ex:
        for k, v in ex.map(lambda j: paged_newest("tiktok", "/tiktok.search_keyword", j[0], j[1],
                                                   {"query": j[1], "sortBy": "date-posted", "datePosted": 180, "route": "koala"},
                                                   "videos", a.cap, 0.002), jobs):
            st[k] = v; print(k, v, flush=True)
    save_state("tiktok", st)


def reddit_query(bid):
    b = BRANDS[bid]
    terms = [f'"{p}"' for p in phrases(b)]
    # Reddit search: OR of exact phrases (same lists as X); geo rule applied client side.
    if bid == "makeawish":
        terms = ['"Make-A-Wish"', '"Make A Wish Canada"', '"Rêves d\'enfants"']
    q = " OR ".join(terms)
    return q[:480]


def do_reddit(a):
    jobs = [(bid, reddit_query(bid)) for bid in a.brands]
    st = {}
    with ThreadPoolExecutor(4) as ex:
        for k, v in ex.map(lambda j: paged_newest("reddit", "/reddit.search", j[0], "q", {"query": j[1], "sort": "new", "timeframe": "year", "route": "bison"},
                                                   "posts", a.cap, 0.002), jobs):
            st[k] = v; print(k, v, flush=True)
    save_state("reddit", st)


# ---------- Threads: walk back by endDate ----------
def threads_job(bid, term, pid, cap):
    s, e = PERIODS[pid]
    end = (e - datetime.timedelta(days=1)).date()
    seen, pages, stop, exhausted = set(), 0, "page cap", False
    for page in range(1, cap + 1):
        body = {"query": term, "startDate": s.date().isoformat(), "endDate": end.isoformat()}
        rp = raw("threads", f"{bid}_{slug(term)}_{pid}_{page:02d}.json")
        try:
            res = run("anyapi", "/threads.search", body=body, raw_path=rp, tag=f"threads|{bid}|{term}|{pid}|p{page}", max_cost=0.004)
        except BudgetExceeded:
            stop = "budget"; break
        pages = page
        posts = (((res.get("output") or {}).get("data") or {}).get("posts")) or []
        new = [p for p in posts if p.get("id") not in seen]
        for p in posts:
            seen.add(p.get("id"))
        if not posts:
            stop, exhausted = "empty", True; break
        if not new:
            stop, exhausted = "no new ids", True; break
        inwin = [p["createdUtc"] for p in posts if p.get("createdUtc") and s.timestamp() <= p["createdUtc"] < e.timestamp()]
        if not inwin:
            stop, exhausted = "no in-window posts", True; break
        nxt = datetime.datetime.fromtimestamp(min(inwin), UTC).date()
        if nxt >= end:
            nxt = end - datetime.timedelta(days=1)
        if nxt < s.date():
            stop, exhausted = "reached start", True; break
        end = nxt
    return f"{bid}|{term}|{pid}", {"pages": pages, "exhausted": exhausted, "stop": stop, "raw": len(seen)}


def do_threads(a):
    jobs = [(bid, t, pid) for bid in a.brands for t in KW_THREADS[bid] for pid in PERIODS]
    st = {}
    with ThreadPoolExecutor(4) as ex:
        for k, v in ex.map(lambda j: threads_job(j[0], j[1], j[2], a.cap), jobs):
            st[k] = v; print(k, v, flush=True)
    save_state("threads", st)


# ---------- News (litescrape Google News, Canada edition, date operators) ----------
def news_query(bid):
    b = BRANDS[bid]
    ph = phrases(b)
    if bid == "makeawish":
        ph = ["Make-A-Wish"] + [p for p in ph if "Rêves" in p]
    q = " OR ".join(f'"{p}"' for p in ph)
    return q


def news_phrases(bid):
    """One Google News query per phrase (a long OR list returned far fewer articles than one phrase).
    Phrases that contain a shorter phrase of the same brand are skipped (already covered)."""
    from brands import _drop_supersets
    b = BRANDS[bid]
    ph = phrases(b)
    if bid == "makeawish":
        ph = ["Make-A-Wish"] + [p for p in ph if "Rêves" in p]
    return _drop_supersets(ph)


def _news_call(bid, phrase, pid, lang, hl, s, e, tag_sfx=""):
    q = f'"{phrase}" after:{(s - datetime.timedelta(days=1)).date()} before:{e.date()}'
    rp = raw("news", f"{bid}_{slug(phrase)}_{pid}{tag_sfx}_{lang}_01.json")
    res = run("litescrape", "/google/news", query={"q": q, "gl": "CA", "hl": hl, "limit": 100},
              raw_path=rp, tag=f"news|{bid}|{phrase}|{pid}{tag_sfx}|{lang}", max_cost=0.001)
    return len(((res.get("output") or {}).get("articles")) or []), q


def do_news(a):
    st = {}
    jobs = [(bid, ph, pid, lang, hl) for bid in a.brands for ph in news_phrases(bid) for pid in PERIODS
            for lang, hl in (("en", "en-CA"), ("fr", "fr-CA"))]
    def one(j):
        bid, ph, pid, lang, hl = j
        s, e = PERIODS[pid]
        try:
            n, q = _news_call(bid, ph, pid, lang, hl, s, e)
            calls, total, capped = 1, n, n >= 100
            if n >= 100:  # split the period by calendar month
                total, capped = 0, False
                cur = s
                while cur < e:
                    nxt = min((cur.replace(day=1) + datetime.timedelta(days=32)).replace(day=1), e)
                    m, _ = _news_call(bid, ph, pid, lang, hl, cur, nxt, tag_sfx="_" + cur.strftime("%m"))
                    calls += 1; total += m; capped = capped or m >= 100
                    cur = nxt
        except BudgetExceeded:
            return f"{bid}|{ph}|{pid}|{lang}", {"pages": 0, "raw": 0, "exhausted": False, "stop": "budget"}
        return f"{bid}|{ph}|{pid}|{lang}", {"pages": calls, "raw": total, "exhausted": not capped, "query": q}
    with ThreadPoolExecutor(6) as ex:
        for k, v in ex.map(one, jobs):
            st[k] = v; print(k, v["pages"], v["raw"], v["exhausted"], flush=True)
    save_state("news", st)


# ---------- YouTube (everyinfra, exact posted_at, sort newest, 1 call per term) ----------
def do_youtube(a):
    st = {}
    jobs = [(bid, t) for bid in a.brands for t in KW[bid]]
    def one(j):
        bid, t = j
        rp = raw("youtube", f"{bid}_{slug(t)}_01.json")
        res = run("everyinfra", "/youtube/search", body={"keyword": t, "sort": "newest", "limit": a.cap}, raw_path=rp,
                  tag=f"youtube|{bid}|{t}", max_cost=0.000778 * a.cap + 0.001)
        out = res.get("output") or {}
        rows = out.get("data") if isinstance(out.get("data"), list) else (out.get("results") or out.get("items") or [])
        return f"{bid}|{t}", {"pages": 1, "raw": len(rows or []), "exhausted": False, "limit": a.cap}
    with ThreadPoolExecutor(4) as ex:
        for k, v in ex.map(one, jobs):
            st[k] = v; print(k, v, flush=True)
    save_state("youtube", st)


# ---------- Instagram hashtag sample (scrapecreators, Google-indexed, last-year) ----------
def do_instagram(a):
    st = {}
    jobs = [(bid, t) for bid in a.brands for t in BRANDS[bid]["hashtags"]]
    def one(j):
        bid, t = j
        seen, pages = set(), 0
        cursor = None
        for page in range(1, a.cap + 1):
            q = {"hashtag": t, "date_posted": "last-year"}
            if cursor:
                q["cursor"] = str(cursor)
            rp = raw("instagram", f"{bid}_{slug(t)}_{page:02d}.json")
            try:
                res = run("scrapecreators", "/instagram/search-hashtag", query=q, raw_path=rp, tag=f"instagram|{bid}|#{t}|p{page}", max_cost=0.003)
            except BudgetExceeded:
                break
            pages = page
            out = res.get("output") or {}
            posts = out.get("posts") or (out.get("data") or {}).get("posts") or []
            for p in posts:
                seen.add(p.get("shortcode") or p.get("id") or p.get("url"))
            cursor = out.get("cursor") or out.get("next_cursor")
            if not posts or not cursor:
                break
        return f"{bid}|#{t}", {"pages": pages, "raw": len(seen), "exhausted": False}
    with ThreadPoolExecutor(4) as ex:
        for k, v in ex.map(one, jobs):
            st[k] = v; print(k, v, flush=True)
    save_state("instagram", st)


# ---------- LinkedIn small sample ----------
def do_linkedin(a):
    st = {}
    jobs = [(bid, KW[bid][0]) for bid in a.brands]
    def one(j):
        bid, t = j
        seen, pages, cursor = set(), 0, None
        for page in range(1, a.cap + 1):
            q = {"query": t, "date_posted": "last-year"}
            if cursor:
                q["cursor"] = str(cursor)
            rp = raw("linkedin", f"{bid}_{slug(t)}_{page:02d}.json")
            try:
                res = run("scrapecreators", "/linkedin/search-posts", query=q, raw_path=rp, tag=f"linkedin|{bid}|{t}|p{page}", max_cost=0.003)
            except BudgetExceeded:
                break
            pages = page
            out = res.get("output") or {}
            posts = out.get("posts") or []
            for p in posts:
                seen.add(p.get("url"))
            cursor = out.get("cursor")
            if not posts or not cursor:
                break
        return f"{bid}|{t}", {"pages": pages, "raw": len(seen), "exhausted": False}
    with ThreadPoolExecutor(4) as ex:
        for k, v in ex.map(one, jobs):
            st[k] = v; print(k, v, flush=True)
    save_state("linkedin", st)


# ---------- Facebook sample, Q3 only (anyapi dolphin: flat price per call, up to 20 results) ----------
def do_facebook(a):
    st = {}
    s, e = PERIODS["2026-Q3"]
    for bid in a.brands:
        t = KW[bid][0]
        rp = raw("facebook", f"{bid}_{slug(t)}_2026-Q3_01.json")
        try:
            res = run("anyapi", "/facebook.search_posts", body={"query": t, "limit": 10, "startDate": s.date().isoformat(),
                      "endDate": (e - datetime.timedelta(days=1)).date().isoformat(), "route": "fox"},
                      raw_path=rp, tag=f"facebook|{bid}|{t}|2026-Q3", max_cost=0.025)
        except BudgetExceeded:
            break
        out = res.get("output") or {}
        items = out.get("items") or (out.get("data") or {}).get("items") or []
        st[f"{bid}|{t}|2026-Q3"] = {"pages": 1, "raw": len(items), "exhausted": False, "cost": res.get("cost")}
        print(bid, len(items), res.get("cost"), flush=True)
    save_state("facebook", st)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("platform")
    ap.add_argument("--cap", type=int, default=20)
    ap.add_argument("--brands", default=",".join(BRAND_IDS))
    a = ap.parse_args()
    a.brands = a.brands.split(",")
    globals()["do_" + a.platform](a)
