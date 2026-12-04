"""Parse every raw file, dedup, classify against all 7 brands, and write mentions.csv.

Rules (see brands.classify):
  * dedup by platform + item id (or URL)
  * out_of_period  -> item timestamp outside both periods (UTC)
  * retweet        -> pure repost on X ("RT @...")
  * no_phrase_match-> text has no brand phrase / hashtag / handle (rows only for the brand whose query fetched it)
  * disambiguation -> brand rule failed (e.g. #CampDay without Tim Hortons context)
  * not_canada     -> geo brand with no Canadian signal
One item that matches several brands gives one row per brand.
"""
import csv, glob, json, os, re, sys, datetime, email.utils
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brands import BRANDS, BRAND_IDS, PERIODS, UTC, classify, period_of, phrases, norm, FULL_GEO_RE
from monid_run import BASE

RAW = os.path.join(BASE, "raw")
OUT = os.path.join(BASE, "mentions.csv")
FIELDS = ["platform", "brand_id", "period", "item_id", "url", "created_utc_iso", "author", "author_followers", "text",
          "likes", "comments", "shares", "views", "lang", "matched_phrase", "geo_ok", "kept", "drop_reason", "mention_type"]

CANADIAN_OUTLETS = ["cbc", "ctv", "global news", "globalnews", "toronto star", "thestar", "national post", "globe and mail",
                    "theglobeandmail", "citynews", "cp24", "chek", "castanet", "narcity", "blogto", "la presse", "lapresse",
                    "le devoir", "radio-canada", "radio canada", "tva", "journal de montreal", "journal de quebec",
                    "canadian press", "postmedia", "the canadian press", "ottawa citizen", "montreal gazette", "calgary herald",
                    "edmonton journal", "vancouver sun", "winnipeg free press", "halifax examiner", "saltwire", "chronicle herald",
                    "insauga", "dailyhive", "daily hive", "bnn", "financial post", "macleans", "maclean's", "noovo", "98.5",
                    "cjad", "680 news", "newstalk 1010", "global montreal", "hamilton spectator", "london free press",
                    "kitchener today", "baytoday", "sudbury.com", "tbnewswatch", "nanaimo", "times colonist", "infotel",
                    "kelowna", "regina leader", "starphoenix", "guelph today", "barrie today", "collingwood today",
                    "village media", "metroland", "toronto sun", "ottawa sun", "winnipeg sun", "calgary sun", "edmonton sun"]


GENERIC_NEWS_QUERIES = ['"Rêves d\'enfants"', '"Jour des camps"', '"Camps Tim"']


def ts_from(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return datetime.datetime.fromtimestamp(v / 1000 if v > 1e12 else v, UTC)
    s = str(v)
    if re.match(r"^\d+(\.\d+)?$", s):
        return ts_from(float(s))
    try:
        return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)
    except Exception:
        pass
    try:
        return email.utils.parsedate_to_datetime(s).astimezone(UTC)
    except Exception:
        return None


def source_brand_from_path(path):
    base = os.path.basename(path)
    for bid in BRAND_IDS:
        if base.startswith(bid + "_"):
            return {bid}
    return set()


def source_brands_from_input(inp):
    s = norm(json.dumps(inp, ensure_ascii=False))
    out = set()
    for bid in BRAND_IDS:
        for p in phrases(BRANDS[bid]) + BRANDS[bid].get("hashtags", []) + (["make a wish"] if bid == "makeawish" else []):
            if norm(p) in s:
                out.add(bid); break
    return out


def load(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return None


def iter_monid(platform):
    """yield (raw_run_json, source_brands) for every monid raw file of a platform."""
    for f in glob.glob(os.path.join(RAW, platform, "**", "*.json"), recursive=True):
        d = load(f)
        if not d or d.get("status") != "COMPLETED":
            continue
        sb = source_brand_from_path(f) or source_brands_from_input(d.get("input"))
        yield f, d, sb


def g(d, *keys, default=None):
    for k in keys:
        if isinstance(d, dict) and d.get(k) is not None:
            return d.get(k)
    return default


# ---------------- per-platform normalisers -> dict(item fields) ----------------
def items_x():
    for f, d, sb in iter_monid("x"):
        for it in ((d.get("output") or {}).get("data") or {}).get("items") or []:
            yield sb, {"item_id": it.get("id"), "url": it.get("url"), "created": ts_from(it.get("createdUtc")),
                       "author": it.get("authorUsername"), "author_name": it.get("authorName"),
                       "author_followers": it.get("authorFollowers"), "text": it.get("text") or "",
                       "likes": it.get("likeCount"), "comments": it.get("replyCount"),
                       "shares": (it.get("retweetCount") or 0) + (it.get("quoteCount") or 0), "views": it.get("viewCount"),
                       "lang": it.get("lang"), "retweet": (it.get("text") or "").startswith("RT @")}


def items_tiktok():
    for f, d, sb in iter_monid("tiktok"):
        for it in ((d.get("output") or {}).get("data") or {}).get("videos") or []:
            tags = " ".join("#" + t for t in (it.get("hashtags") or []) if isinstance(t, str))
            yield sb, {"item_id": it.get("id"), "url": it.get("url"), "created": ts_from(it.get("createdUtc")),
                       "author": it.get("author"), "author_name": it.get("authorName"), "author_followers": it.get("authorFollowers"),
                       "text": (it.get("caption") or "") + (" " + tags if tags and tags not in (it.get("caption") or "") else ""),
                       "likes": it.get("likes"), "comments": it.get("comments"), "shares": it.get("shares"),
                       "views": it.get("views"), "lang": None, "geo_extra": it.get("locationName") or ""}


def items_reddit():
    for f, d, sb in iter_monid("reddit"):
        for it in ((d.get("output") or {}).get("data") or {}).get("posts") or []:
            yield sb, {"item_id": it.get("id"), "url": "https://www.reddit.com" + (it.get("permalink") or ""),
                       "created": ts_from(it.get("createdUtc")), "author": it.get("author"), "author_name": "",
                       "author_followers": None, "text": (it.get("title") or "") + " \n " + (it.get("selftext") or ""),
                       "likes": it.get("score"), "comments": it.get("numComments"), "shares": None, "views": None,
                       "lang": None, "geo_extra": "r/" + (it.get("subreddit") or "")}


    # scrapecreators depth attempt (data saved separately from the run wrapper)
    for f in glob.glob(os.path.join(RAW, "reddit", "sc_files", "*.data.json")):
        d = load(f) or {}
        sb = source_brand_from_path(f)
        for it in d.get("posts") or []:
            yield sb, {"item_id": it.get("id"), "url": "https://www.reddit.com" + (it.get("permalink") or ""),
                       "created": ts_from(it.get("created_utc")), "author": it.get("author"), "author_name": "",
                       "author_followers": None, "text": (it.get("title") or "") + " \n " + (it.get("selftext") or ""),
                       "likes": it.get("score"), "comments": it.get("num_comments"), "shares": None, "views": None,
                       "lang": None, "geo_extra": "r/" + (it.get("subreddit") or "")}


def items_threads():
    for f, d, sb in iter_monid("threads"):
        for it in ((d.get("output") or {}).get("data") or {}).get("posts") or []:
            yield sb, {"item_id": it.get("id") or it.get("code"), "url": it.get("url"), "created": ts_from(it.get("createdUtc")),
                       "author": it.get("username"), "author_name": it.get("fullName"), "author_followers": None,
                       "text": it.get("text") or "", "likes": it.get("likeCount"), "comments": it.get("replyCount"),
                       "shares": (it.get("repostCount") or 0) + (it.get("quoteCount") or 0), "views": None, "lang": None}


def items_news():
    for f, d, sb in iter_monid("news"):
        q = ((d.get("input") or {}).get("query") or {}).get("q") or ((d.get("input") or {}).get("queryParams") or {}).get("q") or ""
        for it in (d.get("output") or {}).get("articles") or []:
            yield sb, {"item_id": it.get("link"), "url": it.get("link"), "created": ts_from(it.get("published_at")),
                       "author": it.get("source"), "author_name": it.get("source_url") or "", "author_followers": None,
                       "text": it.get("title") or "", "likes": None, "comments": None, "shares": None, "views": None,
                       "lang": "fr" if "hl=fr" in json.dumps(d.get("input")) or "fr-CA" in json.dumps(d.get("input")) else "en",
                       "query": q, "outlet": (it.get("source") or "") + " " + (it.get("source_url") or "")}


def items_youtube():
    for f, d, sb in iter_monid("youtube"):
        for it in (d.get("output") or {}).get("results") or []:
            yield sb, {"item_id": it.get("id"), "url": it.get("url"), "created": ts_from(it.get("posted_at")),
                       "author": it.get("author_username"), "author_name": it.get("author_name"),
                       "author_followers": it.get("author_follower_count"),
                       "text": (it.get("title") or "") + " \n " + (it.get("text") or ""), "likes": it.get("like_count"),
                       "comments": it.get("comment_count"), "shares": None, "views": it.get("view_count"), "lang": None}


def items_instagram():
    for f, d, sb in iter_monid("instagram"):
        for it in (d.get("output") or {}).get("posts") or []:
            owner = it.get("owner") or {}
            yield sb, {"item_id": it.get("shortcode") or it.get("id"), "url": it.get("url"),
                       "created": ts_from(g(it, "taken_at", "taken_at_timestamp", "timestamp")),
                       "author": owner.get("username") or it.get("username"), "author_name": owner.get("full_name") or "",
                       "author_followers": g(owner, "follower_count", "followers"),
                       "text": it.get("caption") or "", "likes": g(it, "like_count", "likes"),
                       "comments": g(it, "comment_count", "comments"), "shares": None,
                       "views": g(it, "video_view_count", "video_play_count", "view_count"), "lang": None,
                       "geo_extra": json.dumps(it.get("location") or "")}


def items_linkedin():
    for f, d, sb in iter_monid("linkedin"):
        for it in (d.get("output") or {}).get("posts") or []:
            au = it.get("author") or {}
            yield sb, {"item_id": it.get("activityUrn") or it.get("url"), "url": it.get("url"),
                       "created": ts_from(it.get("datePublished")),
                       "author": (au.get("url") or au.get("name") or "").rstrip("/").split("/")[-1] if isinstance(au, dict) else str(au),
                       "author_name": au.get("name") if isinstance(au, dict) else "", "author_followers": g(au, "followers", "followerCount"),
                       "text": it.get("description") or it.get("text") or "", "likes": it.get("likeCount"),
                       "comments": it.get("commentCount"), "shares": None, "views": None, "lang": None}


def items_facebook():
    for f, d, sb in iter_monid("facebook"):
        out = d.get("output") or {}
        rows = out.get("items") or (out.get("data") or {}).get("items") or []
        for it in rows:
            au = (g(it, "authorUrl", default="") or "").rstrip("/").split("/")[-1]
            yield sb, {"item_id": g(it, "id", "postId", "url"), "url": g(it, "url", "postUrl", "link"),
                       "created": ts_from(g(it, "createdUtc", "time", "timestamp", "date")),
                       "author": au or g(it, "authorName", default=""),
                       "author_name": g(it, "authorName", default=""), "author_followers": None,
                       "text": g(it, "text", "message", default="") or "", "likes": g(it, "reactionCount", "likes"),
                       "comments": g(it, "comments", "commentCount"), "shares": g(it, "shares", "shareCount"),
                       "views": g(it, "views", "viewCount"), "lang": None}


def items_bluesky():
    for f in glob.glob(os.path.join(RAW, "bluesky", "*.json")):
        d = load(f)
        if not d:
            continue
        sb = source_brand_from_path(f)
        for p in d.get("posts") or []:
            rec = p.get("record") or {}
            h = (p.get("author") or {}).get("handle", "")
            rkey = p["uri"].rsplit("/", 1)[-1]
            yield sb, {"item_id": p["uri"], "url": f"https://bsky.app/profile/{h}/post/{rkey}", "created": ts_from(rec.get("createdAt")),
                       "author": h, "author_name": (p.get("author") or {}).get("displayName") or "", "author_followers": None,
                       "text": rec.get("text") or "", "likes": p.get("likeCount"), "comments": p.get("replyCount"),
                       "shares": (p.get("repostCount") or 0) + (p.get("quoteCount") or 0), "views": None,
                       "lang": ",".join(rec.get("langs") or [])}


PLATFORMS = {"x": items_x, "tiktok": items_tiktok, "reddit": items_reddit, "threads": items_threads, "news": items_news,
             "youtube": items_youtube, "instagram": items_instagram, "linkedin": items_linkedin, "facebook": items_facebook,
             "bluesky": items_bluesky}


OUTLET_RE = re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(norm(c)) for c in CANADIAN_OUTLETS) + r")(?![a-z0-9])")


def news_canadian(it):
    """Canadian outlet: source on a .ca domain, or a known Canadian outlet name as whole words (so WTVA != TVA)."""
    o = it.get("outlet", "").lower()
    return bool(re.search(r"\.ca(/|\s|$)", o)) or bool(OUTLET_RE.search(norm(it.get("outlet", ""))))


def main():
    rows = []
    stats = {}
    for plat, fn in PLATFORMS.items():
        items, srcs = {}, {}
        for sb, it in fn():
            k = it["item_id"] or it["url"]
            if not k:
                continue
            if k not in items:
                items[k] = it; srcs[k] = set()
            srcs[k] |= sb
        stats[plat] = len(items)
        for k, it in items.items():
            per = period_of(it["created"]) if it["created"] else None
            text = it["text"] or ""
            ctx = text + " " + it.get("geo_extra", "")
            for bid in BRAND_IDS:
                c = classify(bid, ctx, it.get("author") or "", it.get("author_name") or "", plat)
                generic_q = any(gq in (it.get("query") or "") for gq in GENERIC_NEWS_QUERIES)
                if plat == "news" and bid in srcs[k]:
                    # Google matched the quoted phrase in the article; only the title is returned.
                    # Not for generic French phrases (ordinary words): those need the brand in the headline.
                    if not c["match"] and not generic_q:
                        c = {"match": "query:" + (it.get("query") or "")[:80], "geo_ok": True, "reason": None, "mention_type": "news"}
                        if BRANDS[bid]["needs_geo_filter"]:
                            c["geo_ok"] = news_canadian(it) or bool(FULL_GEO_RE.search(norm(text)))
                            if not c["geo_ok"]:
                                c["reason"] = "not_canada"
                    elif c["reason"] == "not_canada" and news_canadian(it):
                        c = dict(c, geo_ok=True, reason=None, mention_type="news")
                elif plat == "news" and c["reason"] == "not_canada" and news_canadian(it):
                    c = dict(c, geo_ok=True, reason=None, mention_type="news")
                if not c["match"] and bid not in srcs[k]:
                    continue  # unrelated brand, no row
                reason = None
                if per is None:
                    reason = "out_of_period"
                elif it.get("retweet"):
                    reason = "retweet"
                else:
                    reason = c["reason"]
                rows.append({
                    "platform": plat, "brand_id": bid, "period": per or "", "item_id": k, "url": it["url"],
                    "created_utc_iso": it["created"].isoformat() if it["created"] else "",
                    "author": it.get("author") or "", "author_followers": it.get("author_followers") if it.get("author_followers") is not None else "",
                    "text": re.sub(r"\s+", " ", text)[:280], "likes": it.get("likes") if it.get("likes") is not None else "",
                    "comments": it.get("comments") if it.get("comments") is not None else "",
                    "shares": it.get("shares") if it.get("shares") is not None else "",
                    "views": it.get("views") if it.get("views") is not None else "", "lang": it.get("lang") or "",
                    "matched_phrase": c["match"] or "", "geo_ok": bool(c["geo_ok"]), "kept": reason is None,
                    "drop_reason": reason or "", "mention_type": c["mention_type"] if reason is None else "",
                })
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    print("unique items per platform:", stats)
    print("rows", len(rows), "kept", sum(r["kept"] for r in rows))


if __name__ == "__main__":
    main()
