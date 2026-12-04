"""Build summary.json from mentions.csv, state/*.json, run_log.jsonl and raw/google_trends.

python build_summary.py
Every count comes from rows in mentions.csv (kept == True). Coverage comes from the collector state files.
"""
import csv, json, os, sys, glob, datetime, collections, subprocess, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brands import BRAND_IDS, PERIODS, UTC
from monid_run import BASE, LOG, START_BALANCE, balance

ST = os.path.join(BASE, "state")


def st(name):
    p = os.path.join(ST, f"{name}_state.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def x_gap_new():
    base, gap = set(), set()
    for f in glob.glob(os.path.join(BASE, "raw", "x", "**", "*.json"), recursive=True):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        ids = {i["id"] for i in (((d.get("output") or {}).get("data") or {}).get("items") or [])}
        (gap if "_gap" in os.path.basename(f) else base).update(ids)
    return len(gap - base)


X_GAP_NEW = x_gap_new()
rows = list(csv.DictReader(open(os.path.join(BASE, "mentions.csv"), encoding="utf-8")))
log = [json.loads(l) for l in open(LOG, encoding="utf-8") if l.strip()]
spend = round(sum(float(e.get("cost") or 0) for e in log), 5)
bal = balance()

PLATFORMS = ["x", "tiktok", "reddit", "youtube", "threads", "news", "instagram", "bluesky", "linkedin", "facebook"]
PIDS = list(PERIODS)

# ---------- counts / engagement ----------
counts = {p: {pl: {b: 0 for b in BRAND_IDS} for pl in PLATFORMS} for p in PIDS}
by_type = {p: {pl: {b: collections.Counter() for b in BRAND_IDS} for pl in PLATFORMS} for p in PIDS}
eng = {p: {pl: {b: {"likes": 0, "comments": 0, "shares": 0, "views": 0} for b in BRAND_IDS} for pl in PLATFORMS} for p in PIDS}
raw_n = collections.Counter(); kept_n = collections.Counter()
for r in rows:
    if r["period"] in PERIODS:
        raw_n[(r["platform"], r["brand_id"], r["period"])] += 1
    if r["kept"] != "True":
        continue
    p, pl, b = r["period"], r["platform"], r["brand_id"]
    counts[p][pl][b] += 1
    kept_n[(pl, b, p)] += 1
    by_type[p][pl][b][r["mention_type"]] += 1
    for k in ("likes", "comments", "shares", "views"):
        try:
            eng[p][pl][b][k] += int(float(r[k])) if r[k] not in ("", None) else 0
        except ValueError:
            pass
totals = {p: {b: sum(counts[p][pl][b] for pl in PLATFORMS) for b in BRAND_IDS} for p in PIDS}
CORE = ["x", "bluesky", "news", "reddit"]  # keyword-search platforms with full-period coverage (not fixed-size samples)
totals_core = {p: {b: sum(counts[p][pl][b] for pl in CORE) for b in BRAND_IDS} for p in PIDS}

# ---------- coverage ----------
SAMPLED = {"tiktok", "youtube", "instagram", "linkedin", "facebook", "threads"}


def pbp(fn):
    """status: exhausted = paging/date-walk reached the period start with no cap hit; capped = a page/depth cap
    stopped collection before the period start; sampled = endpoint returns a ranked subset; skipped = not collected."""
    out = {}
    for b in BRAND_IDS:
        for p in PIDS:
            pages, exh = fn(b, p)
            if pages == 0:
                status = "skipped"
            elif PL in SAMPLED:
                status = "sampled"
            else:
                status = "exhausted" if exh else "capped"
            out[f"{b}|{p}"] = {"pages": pages, "exhausted": exh, "status": status,
                               "raw": raw_n[(PL, b, p)], "kept": kept_n[(PL, b, p)]}
    return out


cov = {}
# X
xs = st("x")
def x_fn(b, p):
    ks = [(k, v) for k, v in xs.items() if k.startswith(f"{b}|{p}|")]
    pages = sum(v["pages"] for k, v in ks)
    weekly = [v for k, v in ks if k.split("|")[2] != "all"]
    exh = bool(weekly) and all(v["stop"] not in ("page cap",) and not v["stop"].startswith(("budget", "status")) for v in weekly)
    return pages, exh
PL = "x"
cov["x"] = {"endpoint": "anyapi /twitter.search (queryType Latest)", "method": "keyword search", "date_filter": "server",
            "notes": "OR-joined exact phrases, French names, hashtags, @handles and from:handles; generic terms of geo brands "
                     "ANDed with a 14-term Canada geo clause. since_time/until_time epoch windows, -filter:retweets. "
                     "Breadth pass per period, then weekly slices (cap 25 pages each), then a gap-fill pass that re-queried "
                     "[slice start, earliest post] for every slice, then v1.1 French supplemental queries (weekly). Pages are counted across all passes. exhausted = every "
                     "weekly/gap slice ended on an empty page or no new ids (none hit the page cap).",
            "per_brand_period": pbp(x_fn)}

# TikTok
ts_ = st("tiktok")
from collect_other import KW, KW_THREADS
def tk_fn(b, p):
    ks = [v for k, v in ts_.items() if k.startswith(b + "|")]
    return sum(v["pages"] for v in ks), bool(ks) and all(v["stop"] == "reached before 2026-07-01" for v in ks)
PL = "tiktok"
cov["tiktok"] = {"endpoint": "anyapi /tiktok.search_keyword (route koala, sortBy date-posted, datePosted 180)", "method": "keyword search",
                 "date_filter": "client", "notes": "One keyword per main English and French name (geo brands use the name + 'Canada'). "
                 "One newest-first fetch per term covers both periods; pages are shared by Q3 and Q4. exhausted = paging "
                 "reached posts older than 2026-07-01 for every term. TikTok search depth is shallow (often 1 to 3 pages), "
                 "so treat counts as a sample.", "per_brand_period": pbp(tk_fn)}

# Reddit
rs = st("reddit")
def rd_fn(b, p):
    ks = {k: v for k, v in rs.items() if k.startswith(b + "|")}
    pages = sum(v["pages"] for v in ks.values())
    main = {k: v for k, v in ks.items() if k.endswith("|q")}
    if b == "makeawish" and "makeawish|geo" in ks:
        main = {"makeawish|geo": ks["makeawish|geo"]}  # geo query covers every keepable Make-A-Wish post
    # Reddit ends deep queries with an empty page (~500 posts), so an empty page alone is not exhaustion:
    # exhausted = earliest post fetched is before the period start, or the query returned under one full page in total.
    start = PERIODS[p][0].isoformat()[:10]
    reached = all((v.get("earliest_utc") or "0") < start or v["raw"] < 25 for v in main.values())
    return pages, bool(main) and reached
PL = "reddit"
cov["reddit"] = {"endpoint": "anyapi /reddit.search (route bison, sort new, timeframe year)", "method": "keyword search", "date_filter": "client",
                 "notes": "One OR query of quoted exact + French phrases per brand, newest first, paged until posts older than "
                          "2026-07-01. Reddit stops returning results after about 500 posts (page 21 empty). SickKids reached only "
                          "2026-09-29, so its Q3 Reddit count is a floor. Make-A-Wish used a geo-clause query (same clause as X) "
                          "after the plain query hit the same depth limit at 2026-11-14; both queries' items are included. "
                          "Depth attempt for SickKids on scrapecreators /reddit/search stopped at about 250 posts (2026-11-03), "
                          "so SickKids Q3 stays capped. v1.1 French names ran as one extra query per brand (key '<brand>|fr11').",
                 "per_brand_period": pbp(rd_fn)}

# YouTube
ys = st("youtube")
PL = "youtube"
cov["youtube"] = {"endpoint": "everyinfra /youtube/search (sort newest, limit 50)", "method": "keyword search", "date_filter": "client",
                  "notes": "One call of 50 results per main English/French name (geo brands: name + 'Canada'). YouTube's 'newest' "
                           "order is loose and there is no paging, so most results predate the periods. Sample only.",
                  "per_brand_period": pbp(lambda b, p: (sum(v["pages"] for k, v in ys.items() if k.startswith(b + "|")), False))}

# Threads
th = st("threads")
def th_fn(b, p):
    ks = [v for k, v in th.items() if k.startswith(b + "|") and k.endswith("|" + p)]
    return sum(v["pages"] for v in ks), bool(ks) and all(v["exhausted"] for v in ks)
PL = "threads"
cov["threads"] = {"endpoint": "anyapi /threads.search (route giraffe, startDate/endDate)", "method": "keyword search (treated as sample)", "date_filter": "server",
                  "notes": "One keyword per main English/French name, per period, walking endDate back until the period start. "
                           "Threads search returned no posts at all for UNICEF Canada, Tims Camps, Tim Hortons Foundation Camps, "
                           "Children's Miracle Network, Miracle Treat Day and every French name (rechecked UNICEF Canada on the fox "
                           "route and on scrapecreators /threads/search: also 0). The endpoint documents that multi-word searches "
                           "often return nothing even when posts exist, so zeros here are not proof of no mentions.",
                  "per_brand_period": pbp(th_fn)}

# News
ns = st("news")
def nw_fn(b, p):
    ks = [v for k, v in ns.items() if k.startswith(b + "|") and f"|{p}|" in k]
    return sum(v["pages"] for v in ks), bool(ks) and all(v["exhausted"] for v in ks)
PL = "news"
cov["news"] = {"endpoint": "litescrape /google/news (gl=CA, hl=en-CA and fr-CA, limit 100)", "method": "keyword search", "date_filter": "server",
               "notes": "One query per exact/French phrase (supersets dropped) with after:/before: date operators, Canada edition "
                        "in English and French; queries returning 100 were split by month. A first pass with one long OR query "
                        "per brand is also included (deduplicated by link). Only the headline is returned, so an article Google "
                        "matched on the quoted phrase counts even when the headline lacks it (matched_phrase starts with 'query:'). "
                        "Geo brands keep only Canadian outlets (.ca domain or known outlet name as whole words) or Canadian places in "
                        "the headline. Google News returns a ranked subset, so 'exhausted' only means no query hit the 100 cap, "
                        "not that every article was found.",
               "per_brand_period": pbp(nw_fn)}

# Instagram
ig = st("instagram")
PL = "instagram"
cov["instagram"] = {"endpoint": "scrapecreators /instagram/search-hashtag (date_posted last-year)", "method": "hashtag sample",
                    "date_filter": "client", "notes": "2 pages (about 20 posts) per brand hashtag from queries.json; Google-indexed, "
                    "not chronological. Sample only.",
                    "per_brand_period": pbp(lambda b, p: (sum(v["pages"] for k, v in ig.items() if k.startswith(b + "|")), False))}

# Bluesky
bs = st("bluesky")
def bs_fn(b, p):
    ks = [v for k, v in bs.items() if k.startswith(b + "|") and k.endswith("|" + p)]
    return sum(v["pages"] for v in ks), bool(ks) and all(v["exhausted"] for v in ks)
PL = "bluesky"
cov["bluesky"] = {"endpoint": "Bluesky AppView app.bsky.feed.searchPosts at api.bsky.app (free, no auth)", "method": "keyword search",
                  "date_filter": "server", "notes": "public.api.bsky.app returned HTTP 403; api.bsky.app worked. One query per phrase "
                  "and hashtag per period with since/until. Cursor paging returns HTTP 403 without auth, so windows with a full "
                  "page (100) were split in half until each returned fewer than 100. No Monid cost.",
                  "per_brand_period": pbp(bs_fn)}

# LinkedIn
li = st("linkedin")
PL = "linkedin"
cov["linkedin"] = {"endpoint": "scrapecreators /linkedin/search-posts (date_posted last-year)", "method": "keyword search",
                   "date_filter": "client", "notes": "Small sample: 2 pages (about 20 posts) per brand on the main English name. "
                   "Google-indexed results, not chronological.",
                   "per_brand_period": pbp(lambda b, p: (sum(v["pages"] for k, v in li.items() if k.startswith(b + "|")), False))}

# Facebook
fb = st("facebook")
PL = "facebook"
cov["facebook"] = {"endpoint": "anyapi /facebook.search_posts (route fox, $0.0204 per call, startDate/endDate)", "method": "keyword search",
                   "date_filter": "server", "notes": "Sample: Q3 only, one call of max 10 results per brand on the main English name. "
                   "The anyapi route was used instead of everyinfra /facebook/search ($0.016 per result) because it is a flat "
                   "$0.0204 per call for the same 10 results; the cheaper dolphin route refused the date filter (not charged). "
                   "Q4 not collected.",
                   "per_brand_period": pbp(lambda b, p: (1 if p == "2026-Q3" and any(k.startswith(b + "|") for k in fb) else 0, False))}

for pl, c in cov.items():
    sts = collections.Counter(v["status"] for v in c["per_brand_period"].values())
    c["status_summary"] = dict(sts)

# ---------- Google Trends ----------
def trends():
    d = os.path.join(BASE, "raw", "google_trends")
    A = json.load(open(os.path.join(d, "call_A.json"), encoding="utf-8"))["output"]["results"]
    B = json.load(open(os.path.join(d, "call_B.json"), encoding="utf-8"))["output"]["results"]
    anchor = "Ronald McDonald House"
    sa = sum(r["values"][anchor] for r in A); sb = sum(r["values"][anchor] for r in B)
    factor = sa / sb if sb else None
    bmap = {r["date_from"]: r for r in B}
    weekly = []
    for r in A:
        if not ("2026-06-28" <= r["date_from"] <= "2026-12-01"):
            continue
        row = {"week_start": r["date_from"], "week_end": r["date_to"], "partial": r.get("partial")}
        for k, v in r["values"].items():
            row[k] = v
        br = bmap.get(r["date_from"])
        if br and factor:
            for k, v in br["values"].items():
                if k != anchor:
                    row[k] = round(v * factor, 2)
        weekly.append(row)
    names = [k for k in weekly[0] if k not in ("week_start", "week_end", "partial")] if weekly else []
    avgs = {}
    for p, (s, e) in PERIODS.items():
        wk = [w for w in weekly if s.date().isoformat() <= w["week_start"] < e.date().isoformat()]
        avgs[p] = {"weeks": len(wk), "first_week": wk[0]["week_start"] if wk else None,
                   **{n: round(sum(w[n] for w in wk) / len(wk), 2) if wk else None for n in names}}
    alt = None
    cp = os.path.join(d, "call_C.json")
    if os.path.exists(cp):
        C = json.load(open(cp, encoding="utf-8"))["output"]["results"]
        sc = sum(r["values"][anchor] for r in C)
        fc = sa / sc if sc else None
        alt = {"term": "Make A Wish", "rescale_factor": round(fc, 4) if fc else None,
               "note": "Test call (anchor + 'Make A Wish' without hyphens) because 'Make-A-Wish' was 0 in 49 of 53 weeks. "
                       "Without hyphens Google also counts the everyday phrase 'make a wish', so this overstates interest in "
                       "the charity. Reported for context only; period_avg keeps the spec spelling."}
        for p_, (s_, e_) in PERIODS.items():
            wk = [r for r in C if s_.date().isoformat() <= r["date_from"] < e_.date().isoformat()]
            alt[p_] = round(sum(r["values"]["Make A Wish"] * fc for r in wk) / len(wk), 2) if wk and fc else None
    to_bid = {"Ronald McDonald House": "rmhc", "SickKids": "sickkids", "Make-A-Wish": "makeawish", "UNICEF": "unicef",
              "Kids Help Phone": "khp", "Tims Camps": "timscamps", "Children's Miracle Network": "cmn"}
    period_avg = {p: {to_bid[n]: avgs[p][n] for n in names if n in to_bid} for p in avgs}
    return {"endpoint": "everyinfra /google_trends/interest_over_time", "country": "CA", "time_window": "year (weekly points)",
            "period_avg": period_avg,
            "makeawish_alt_no_hyphens": alt,
            "calls": {"A": list(A[0]["values"].keys()), "B": list(B[0]["values"].keys())},
            "rescale": {"anchor": anchor, "method": "B values x (sum of anchor in A / sum of anchor in B) over all 53 weeks",
                        "factor": round(factor, 4) if factor else None, "anchor_sum_A": sa, "anchor_sum_B": sb},
            "period_averages": avgs, "weekly_rescaled": weekly,
            "notes": "Relative search interest (0 to 100 on call A's scale), not counts. Weeks are assigned to a period by their "
                     "start date (Sunday), so the first Q3 week starts 2026-07-05 and the 2026-06-28 week is excluded. "
                     "'UNICEF' is the global term (not 'UNICEF Canada'). Tims Camps and Children's Miracle Network are below "
                     "Google Trends' resolution on this scale (values near 0), which means low interest, not zero searches. "
                     "Make-A-Wish (hyphenated, the spec short name) is 0 in 49 of 53 weeks; see makeawish_alt_no_hyphens."}


# ---------- caveats ----------
def caveats():
    c = []
    xcap = [k for k, v in xs.items() if v["stop"] == "page cap" and k.split("|")[2] != "all"]
    c.append(f"X: {len(xcap)} weekly/gap slices hit the 25-page cap: {', '.join(xcap) if xcap else 'none'}. "
             "The anyapi X search often ends a query with an empty page before the window is covered; weekly slices plus a "
             "gap-fill pass were used to recover these. Counts are what the search returned, not X's full firehose.")
    c.append("X geo rule: posts for RMHC, Make-A-Wish and CMN are kept only when the text, display name or handle names a "
             "Canadian place (queries.json canada_geo_terms), a Canada-specific name/handle, or (CMN only) a Canadian member "
             "hospital or partner. Author profile location is not available, so Canadian posts that name no place are dropped. "
             "'Canada' in 'U.S. and Canada' counts as a Canadian signal under this literal rule.")
    c.append("Make-A-Wish: queries.json has no generic phrase, so the plain brand name 'Make-A-Wish' was added as a generic term "
             "(with the geo rule) on X, Reddit, Threads, News and Bluesky. Without this, Canadian posts that say 'Make-A-Wish' "
             "plus a Canadian city would be missed.")
    c.append("Reddit: search stops after about 500 posts (anyapi) or 250 (scrapecreators). SickKids reached back only to "
             "2026-09-29, so SickKids Q3 Reddit is a floor, not a count.")
    c.append("News: CMN Q3 is marked capped because its first-pass OR query returned the 100 maximum and the month-split "
             "re-run returned 0 (Google News inconsistency). Its per-phrase queries were not capped.")
    c.append("TikTok, YouTube, Instagram, LinkedIn and Facebook are samples, not counts: their search endpoints return a ranked "
             "subset (TikTok often 1 to 3 pages; YouTube 50 per term with loose date order; Instagram and LinkedIn 2 pages; "
             "Facebook 10 per brand for Q3 only). Do not compare their absolute numbers to X, Bluesky or News.")
    c.append("Threads search returned 0 posts for UNICEF Canada, both Tims Camps names, both CMN names and every French name. "
             "Threads results exist only for RMHC, SickKids, Make-A-Wish and Kids Help Phone, so Threads SOV is not comparable.")
    c.append("News: Google News returns a ranked subset and only the headline. Single-phrase queries returned different sets "
             "from a long OR query, so both passes are unioned. Articles matched only in the body are tagged matched_phrase "
             "'query:...'.")
    c.append("Bluesky: cursor paging is blocked without auth (HTTP 403), so windows were split in half until each returned "
             "fewer than 100 posts; hitsTotal slightly overstates returned rows.")
    c.append("Q4 2026 is partial (2026-10-01 to 2026-12-01, 62 days) versus Q3 (92 days). Compare shares, not raw volumes.")
    c.append("Kids Help Phone counts include crisis-resource footers (mention_type=resource_footer); owned posts "
             "(mention_type=owned) are included in counts. Use counts_by_mention_type to exclude them.")
    c.append("SickKids counts include hospital mentions (client tracks SickKids as one brand), which makes SickKids far larger "
             "than the other brands on X and News.")
    c.append("Google Trends uses global search terms in Canada ('UNICEF', not 'UNICEF Canada'; 'Make-A-Wish', not 'Make-A-Wish "
             "Canada'), so it measures search interest in the names, not in the Canadian charities only.")
    c.append("Spend includes a few runs that were paid but whose polling failed (rate limited); they were recovered with "
             "'monid runs get' or 'monid runs list' and logged (recovered/reconciled=true). Some pages were fetched twice as a result.")
    c.append("French names follow queries.json v1.1: Make-A-Wish 'Rêves d'enfants' (Fais-un-Vœu retired ~2018), Tims Camps "
             "'Les Camps de la fondation Tim Hortons' / 'Camps Tim' / 'Jour des camps', CMN 'Réseau Miracle pour les Enfants'. "
             "These were added after the main pass as supplemental queries (X weekly slices, TikTok, Threads, Reddit, News, "
             "Bluesky). Fais-un-Vœu results fetched under v1 are kept in raw/ but no longer match, so they count only if they "
             "name the brand another way. 'Rêves d'enfants' and 'Jour des camps' are ordinary French words: they count only "
             "with a capitalised 'Rêves d'enfants' plus a Canadian signal, or with Tim Hortons context, respectively.")
    c.append("Open question from queries.json v1.1: Tim Hortons Foundation Camps appears renamed 'Tim Hortons Youth Foundation' "
             "in Nov 2026 releases; that name was NOT searched, so Q4 Tims Camps may be undercounted.")
    gaps = [v for k, v in xs.items() if "|gap" in k]
    c.append(f"X gap-fill check: {len(gaps)} re-queries of [slice start, earliest post] across all brands added only "
             f"{X_GAP_NEW} new post IDs, so the weekly X slices are treated as exhausted.")
    return c


summary = {
    "generated": datetime.datetime.now(UTC).isoformat(timespec="seconds"),
    "spend_usd": spend, "balance_before": START_BALANCE, "balance_after": bal,
    "spend_check": f"balance drop {round(START_BALANCE - bal, 2) if bal is not None else 'n/a'} vs logged {spend}",
    "runs_logged": len(log),
    "periods": {p: [s.isoformat(), (e - datetime.timedelta(seconds=1)).isoformat()] for p, (s, e) in PERIODS.items()},
    "coverage": cov,
    "counts": counts,
    "counts_total_core_platforms": {"platforms": CORE, "note": "Use this for overall SOV. Reddit SickKids Q3 is a floor "
                                    "(depth cap).", **totals_core},
    "counts_total_all_platforms": {"note": "Includes fixed-size samples (TikTok, YouTube, Instagram, LinkedIn, Facebook, "
                                   "Threads); skewed toward brands with more search terms. Do not use for SOV.", **totals},
    "counts_by_mention_type": {p: {pl: {b: dict(by_type[p][pl][b]) for b in BRAND_IDS} for pl in PLATFORMS} for p in PIDS},
    "engagement": eng,
    "google_trends": trends(),
    "caveats": caveats(),
}
json.dump(summary, open(os.path.join(BASE, "summary.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("spend", spend, "balance", bal)
for p in PIDS:
    print(p)
    print("  " + "platform".ljust(10) + "".join(b.rjust(10) for b in BRAND_IDS))
    for pl in PLATFORMS:
        print("  " + pl.ljust(10) + "".join(str(counts[p][pl][b]).rjust(10) for b in BRAND_IDS))
