"""Build dashboard/src/data/sov.json from counted research files.

Inputs (all in research/):
  queries.json                         brand + period spec
  legacy.json                          Q4 2025 and Q1 2026 figures as the old dashboards rendered them
  deep-research/mentions_*.jsonl       news and web mentions (verified rows only are counted)
  social/mentions.csv                  social posts from Monid (kept rows only are counted)
  social/summary.json                  coverage notes and Google Trends
  copy.json                            per-period summary text and events (written after the three-pass edit)

Run:  python -X utf8 research/build_dataset.py
"""

import csv
import datetime as dt
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("SOV_OUT") or os.path.join(ROOT, "..", "dashboard", "src", "data", "sov.json")
REPORT_OUT = os.environ.get("SOV_REPORT") or os.path.join(ROOT, "counts_report.json")
NEWS_MODE = os.environ.get("SOV_NEWS", "both")  # both | dr | gn | core
EARNED_ONLY = os.environ.get("SOV_EARNED") == "1"
TIMS_SMILE = os.environ.get("SOV_TIMS_SMILE") == "1"  # sensitivity only: count Holiday Smile Cookie items
PRIMARY = {"rmhc": "Ronald McDonald House", "sickkids": "SickKids", "makeawish": "Make-A-Wish Canada", "unicef": "UNICEF Canada",
           "timscamps": "Tim Hortons Foundation Camps", "khp": "Kids Help Phone", "cmn": "Children's Miracle Network"}
MONTHS_RE = "(January|February|March|April|May|June|July|August|September|October|November|December)( 1)?"


def core_query(brand, q):
    p = re.escape('"' + PRIMARY[brand] + '"')
    return bool(re.fullmatch(p + r"( Canada)? " + MONTHS_RE + r" 2026( site:\.ca)?", (q or "").strip()))
csv.field_size_limit(10**7)

spec = json.load(open(os.path.join(ROOT, "queries.json"), encoding="utf-8"))
BRANDS = ["sickkids", "rmhc", "makeawish", "timscamps", "khp", "cmn", "unicef"]
PERIODS = spec["periods"]


def zero():
    return {b: 0 for b in BRANDS}


def period_of(date):
    for pid, p in PERIODS.items():
        if p["start"] <= date <= p["end"]:
            return pid
    return None


def week_start(date):
    d = dt.date.fromisoformat(date)
    return (d - dt.timedelta(days=d.weekday())).isoformat()


def norm_url(u):
    u = (u or "").strip().lower().split("#")[0].split("?")[0].rstrip("/")
    u = re.sub(r"^https?://(www\.|m\.|amp\.)?", "", u)
    return re.sub(r"/amp$", "", u)


SEEN = set()  # (brand, normalized url) across every source


def norm_title(t):
    t = (t or "").lower()
    t = re.split(r"\s[-|]\s(?=[^-|]*$)", t)[0]  # drop trailing " - Outlet"
    return re.sub(r"[^a-z0-9]+", " ", t).strip()[:90]


def first_time(brand, url, title=None, outlet="", check_title=False):
    """URL is always a key. Headlines register for every news row, but only rows from
    Google News (redirect URLs) are checked against them, so syndicated copies on
    different outlets still count separately."""
    u = (brand, "u", norm_url(url))
    t = (brand, "t", norm_title(title)) if title and len(norm_title(title)) > 25 else None
    to = (brand, "to", norm_title(title), (outlet or "").lower()[:12]) if t else None
    if not url or u in SEEN:
        return False
    if check_title and t and (t in SEEN or to in SEEN):
        return False
    SEEN.add(u)
    if t:
        SEEN.add(t)
        SEEN.add(to)
    return True


# Client decision (04 Dec 2026): Tim Hortons Youth Foundation doesn't count Holiday Smile Cookie
# coverage, even when it names the foundation as a beneficiary. Camp Day still counts.
SMILE_RE = re.compile(r"smile.?cookie|biscuits?.sourire|grin about giving", re.I)
COOKIE_RE = re.compile(r"cookie", re.I)  # any cookie mention during the November and December campaign window
SMILE_TITLES = set()
for f in glob.glob(os.path.join(ROOT, "deep-research", "mentions_*.jsonl")):
    for line in open(f, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if r.get("brand_id") == "timscamps" and (r.get("event_tag") or "").startswith("holiday-smile-cookie"):
                SMILE_TITLES.add(norm_title(r.get("title")))
SMILE_TITLES.discard("")
tims_smile_drops = Counter()


def is_smile(*texts, tag="", title=None, date=""):
    holiday = date[5:7] in ("11", "12")
    return (tag.startswith("holiday-smile-cookie") or any(SMILE_RE.search(t or "") for t in texts)
            or (holiday and any(COOKIE_RE.search(t or "") for t in texts))
            or (title is not None and norm_title(title) in SMILE_TITLES))


rows = []  # unified counted rows: brand, channel, date, title, outlet, url, engagement, type, owned

# News and web
for f in sorted(glob.glob(os.path.join(ROOT, "deep-research", "mentions_*.jsonl"))):
    for line in open(f, encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("date_confidence") != "verified" or not r.get("canada_ok", True):
            continue
        if r.get("brand_phrase") == "site_chrome_only":
            continue
        if NEWS_MODE == "gn":
            continue
        if NEWS_MODE == "core" and not core_query(r.get("brand_id"), r.get("query")):
            continue
        date = (r.get("published") or "")[:10]
        month_only = len(date) == 7
        if month_only:
            # Only a month is known: count it when the whole month sits inside one period.
            first, last = date + "-01", date + "-28"
            pid = period_of(first) if period_of(first) == period_of(last) else None
            date = first
        else:
            pid = period_of(date)
        if not pid or r.get("brand_id") not in BRANDS:
            continue
        if r["brand_id"] == "timscamps" and not TIMS_SMILE and is_smile(r.get("title"), r.get("quote"), r.get("url"), tag=r.get("event_tag") or "", date=date):
            tims_smile_drops[("news", pid)] += 1
            continue
        if not first_time(r["brand_id"], r["url"], r.get("title"), r.get("outlet")):
            continue
        rows.append(
            dict(
                brand=r["brand_id"],
                channel="news",
                date=date,
                period=pid,
                title=r.get("title") or "",
                outlet=r.get("outlet") or "",
                url=r["url"],
                engagement=0,
                type=r.get("mention_type") or "",
                owned=r.get("outlet_type") == "brand_owned",
                month_only=month_only,
            )
        )

# Social
# Client instruction: the foundation must be named exactly; "Camp Day" alone doesn't count.
# New name added 04 Dec 2026: Tim Hortons Youth Foundation / Fondation Tim Hortons pour les jeunes.
TIMS_NAMED = re.compile(r"Tim ?Horton'?s? Foundation Camps?|Tim ?Horton'?s? Youth Foundation|Fondation Tim Hortons pour les jeunes|Tim'?s Camps?|@TimsCamps|#TimsCamps|Camps (de la )?(F|f)ondation Tim Hortons|Camps Tim", re.I)

AUTHOR_CAP = 5  # max counted posts per account, per brand, platform and period
author_hits = Counter()
social_drops = Counter()


def substantive(text):
    """True when a post says something beyond @handles, links and hashtags."""
    t = re.sub(r"https?://\S+|[@#][\w.]+", " ", text or "")
    return len(re.sub(r"[^\w]+", "", t)) >= 15


REVIEW = {}
rp = os.path.join(ROOT, "review", "decisions.json")
if os.path.exists(rp):
    REVIEW = json.load(open(rp, encoding="utf-8"))

COUNTED = {"news", "x", "bluesky", "reddit"}

social_csv = os.path.join(ROOT, "social", "mentions.csv")
if os.path.exists(social_csv):
    for r in csv.DictReader(open(social_csv, encoding="utf-8")):
        if str(r.get("kept")).lower() not in ("true", "1"):
            continue
        date = (r.get("created_utc_iso") or "")[:10]
        pid = period_of(date)
        if not pid or r.get("brand_id") not in BRANDS:
            continue
        if r["platform"] not in COUNTED:
            continue
        if r["platform"] == "news" and NEWS_MODE in ("dr", "core"):
            continue
        rid = f'{r["platform"]}:{r.get("item_id")}:{r["brand_id"]}'
        if rid in REVIEW and not REVIEW[rid].get("keep", True):
            social_drops[("review", r["brand_id"], pid)] += 1
            continue
        if r["brand_id"] == "timscamps" and not TIMS_SMILE and is_smile(r.get("text"), r.get("url"), title=r.get("text") if r["platform"] == "news" else None, date=date):
            tims_smile_drops[(r["platform"], pid)] += 1
            continue
        if r["brand_id"] == "timscamps" and r["platform"] != "news" and not TIMS_NAMED.search(r.get("text") or ""):
            social_drops[("tims_exact_name", r["brand_id"], pid)] += 1
            continue
        if r["platform"] != "news":
            if not substantive(r.get("text")):
                social_drops[("tag_only", r["brand_id"], pid)] += 1
                continue
            ak = (r.get("author", "").lower(), r["brand_id"], r["platform"], pid)
            author_hits[ak] += 1
            if author_hits[ak] > AUTHOR_CAP:
                social_drops[("author_cap", r["brand_id"], pid)] += 1
                continue
        title = (r.get("text") or "") if r["platform"] == "news" else None
        if not first_time(r["brand_id"], r.get("url") or f'{r["platform"]}:{r.get("item_id")}', title, r.get("author"), check_title=r["platform"] == "news"):
            continue
        num = lambda k: int(float(r.get(k) or 0))
        eng = num("likes") + num("comments") + num("shares")
        rows.append(
            dict(
                brand=r["brand_id"],
                channel=r["platform"],
                date=date,
                period=pid,
                title=(r.get("text") or "").strip(),
                outlet="@" + r["author"].lstrip("@") if r.get("author") else r["platform"],
                url=r.get("url") or "",
                engagement=eng,
                type=r.get("mention_type") or "",
                owned=r.get("mention_type") == "owned",
            )
        )

summary = {}
sp = os.path.join(ROOT, "social", "summary.json")
if os.path.exists(sp):
    summary = json.load(open(sp, encoding="utf-8"))

copy = {}
cp = os.path.join(ROOT, "copy.json")
if os.path.exists(cp):
    copy = json.load(open(cp, encoding="utf-8"))

periods_out = []

legacy_full = json.load(open(os.path.join(ROOT, "legacy_full.json"), encoding="utf-8"))
LEG_META = {
    "2025-Q4": dict(label="Q4 2025", start="2025-10-01", end="2025-12-31"),
    "2026-Q1": dict(label="Q1 2026", start="2026-01-01", end="2026-03-31"),
}
for pid, m in LEG_META.items():
    L = legacy_full[pid]
    periods_out.append(dict(id=pid, kind="legacy", label=m["label"], short=m["label"], start=m["start"], end=m["end"],
                            **L))

def row_key(r):
    return f'{r["channel"]}|{norm_url(r["url"])}'


if os.environ.get("SOV_DUMP_SICKKIDS") == "1":
    dump = [dict(id=row_key(r), channel=r["channel"], date=r["date"], outlet=r["outlet"], url=r["url"], text=(r["title"] or "")[:400])
            for r in rows if r["brand"] == "sickkids" and r["channel"] in COUNTED]
    json.dump(dump, open(os.path.join(ROOT, "review", "sickkids_rows.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("dumped", len(dump), file=sys.stderr)

# Client decision (02 Dec 2026): SickKids counts the foundation only, not hospital news.
fp = os.path.join(ROOT, "review", "sickkids_foundation.json")
if os.path.exists(fp):
    FOUNDATION = json.load(open(fp, encoding="utf-8"))
    rows = [r for r in rows if r["brand"] != "sickkids" or FOUNDATION.get(row_key(r), {}).get("keep", False)]

if EARNED_ONLY:
    rows = [r for r in rows if not r.get("owned")]
if TIMS_SMILE:
    # Smile Cookie pages that name only "Tim Hortons Youth Foundation" (events_timscmn.md), uncollected by the v1.2 terms.
    for u in ["cknewstoday.ca/chatham/news/2026/11/29/holiday-smile-cookies-are-back-in-ck", "sarnianewstoday.ca/chatham/news/2026/11/29/holiday-smile-cookies-are-back-in-ck",
              "northernpen.ca/tim-hortons-holiday-smile-cookie-campaign", "orilliamatters.com/local-news/holiday-smile-cookie", "ckhaf.ca/holiday-smile-cookie-week",
              "thefoodbank.ca/library/sweeten-the-season", "thefoodbank.ca/library/holiday-smile-cookie-campaign-kicks-off", "sootoday.com/local-news/tim-hortons-announces-charity-partner",
              "notllocal.com/local-news/smile-cookie-campaign"]:
        rows.append(dict(brand="timscamps", channel="news", date="2026-11-28", period="2026-Q4", title="", outlet="", url="https://" + u, engagement=0, type="", owned=False))
counts_report = {}
for pid, p in PERIODS.items():
    pr = [r for r in rows if r["period"] == pid]
    totals = zero()
    by_channel = defaultdict(zero)
    engagement = zero()
    weekly = defaultdict(zero)
    for r in pr:
        by_channel[r["channel"]][r["brand"]] += 1
        if r["channel"] not in COUNTED:
            continue
        totals[r["brand"]] += 1
        engagement[r["brand"]] += r["engagement"]
        if not r.get("month_only"):
            weekly[week_start(r["date"])][r["brand"]] += 1
    # fill empty weeks
    d = dt.date.fromisoformat(week_start(p["start"]))
    end = dt.date.fromisoformat(p["end"])
    weeks = []
    while d <= end:
        weeks.append({"week": d.isoformat(), "counts": weekly.get(d.isoformat(), zero())})
        d += dt.timedelta(days=7)

    # evidence list: every counted row
    mentions = [
        dict(brand=r["brand"], channel=r["channel"], date=r["date"], title=r["title"][:160], outlet=r["outlet"], url=r["url"], engagement=r["engagement"] or None)
        for r in sorted((r for r in pr if r["channel"] in COUNTED), key=lambda r: r["date"], reverse=True)
        if r["url"]
    ]
    for m in mentions:
        if m["engagement"] is None:
            del m["engagement"]

    trends = (summary.get("google_trends") or {}).get("period_avg", {}).get(pid)
    pc = copy.get("periods", {}).get(pid, {})
    checks_path = os.path.join(ROOT, "checks.json")
    checks = json.load(open(checks_path, encoding="utf-8")).get(pid, []) if os.path.exists(checks_path) else []
    periods_out.append(
        dict(
            id=pid,
            kind="measured",
            label=p["label"].replace(" (to Dec 1)", ""),
            short=p["label"].replace(" (to Dec 1)", ""),
            start=p["start"],
            end=p["end"],
            partial=bool(p.get("partial")),
            totals=totals,
            byChannel={c: by_channel[c] for c in ["news", "x", "bluesky", "reddit"] if c in by_channel},
            engagement=engagement,
            weekly=weeks,
            events=pc.get("events", []),
            checks=checks,
            mentions=mentions,
            summary=pc.get("summary", {"headline": "Summary", "body": []}),
        )
    )
    counts_report[pid] = {"totals": totals, "by_channel": {c: dict(v) for c, v in by_channel.items()}, "owned": Counter(r["brand"] for r in pr if r["owned"])}

dataset = dict(
    generated=dt.date.today().isoformat(),
    brands=[
        dict(id=b["id"], name=b["name"], short=b["short"], french=(b.get("french_phrases") or [None])[0],
             terms=b["exact_phrases"] + b.get("french_phrases", []) + ["#" + h for h in b.get("hashtags", [])] + ["@" + h for h in b.get("handles", {}).get("x", [])],
             **({"focus": True} if b.get("focus") else {}))
        for b in sorted(spec["brands"], key=lambda b: BRANDS.index(b["id"]))
    ],
    periods=periods_out,
    coverage=copy.get("coverage", []),
    caveats=copy.get("caveats", [""]),
)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(dataset, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
counts_report["social_drops"] = {"|".join(k): v for k, v in sorted(social_drops.items())}
counts_report["tims_smile_cookie_drops"] = {"|".join(k): v for k, v in sorted(tims_smile_drops.items())}
json.dump(counts_report, open(REPORT_OUT, "w", encoding="utf-8"), indent=1, default=dict)
print(json.dumps(counts_report, indent=1, default=dict))
print("wrote", OUT, os.path.getsize(OUT), "bytes", file=sys.stderr)
