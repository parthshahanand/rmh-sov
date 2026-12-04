"""Brand config, query construction and the mention classifier, all driven by research/queries.json.

One construction rule for every brand:
  * search terms = exact_phrases + french_phrases + #hashtags + @handles (+ from:handle on X)
  * a term is "Canada-specific" if it names Canada/a province/a Canadian chapter, is French
    (Quebec/Canada-only names), or is a brand-owned Canada handle/hashtag.
  * for brands with needs_geo_filter=true, generic terms are ANDed with a geo OR-clause;
    Canada-specific terms are not.
  * for geo brands whose phrase list has no generic form (Make-A-Wish), the brand's generic
    name is added as a generic term so the geo rule can apply (documented in summary caveats).
"""
import json, os, re, unicodedata, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # research
SPEC = json.load(open(os.path.join(ROOT, "queries.json"), encoding="utf-8"))
BRANDS = {b["id"]: b for b in SPEC["brands"]}
BRAND_IDS = [b["id"] for b in SPEC["brands"]]

UTC = datetime.timezone.utc
PERIODS = {}
for pid, p in SPEC["periods"].items():
    s = datetime.datetime.fromisoformat(p["start"]).replace(tzinfo=UTC)
    e = datetime.datetime.fromisoformat(p["end"]).replace(tzinfo=UTC) + datetime.timedelta(days=1)  # end inclusive
    PERIODS[pid] = (s, e)


def period_of(dt):
    for pid, (s, e) in PERIODS.items():
        if s <= dt < e:
            return pid
    return None


# Short geo clause used inside X queries (the full list is used by the classifier).
GEO_QUERY_TERMS = ["Canada", "Canadian", "Ontario", "Quebec", "Alberta", "\"British Columbia\"", "Toronto",
                   "Montreal", "Vancouver", "Calgary", "Edmonton", "Ottawa", "Winnipeg", "Halifax"]

# Extra generic term for geo brands with no generic exact phrase in the spec.
GENERIC_EXTRA = {"makeawish": ["Make-A-Wish"]}

CANADA_MARKERS = re.compile(r"canada|canadian|ontario|quebec|québec|alberta|\bbc\b|manoir|fondation|fais-un|réseau", re.I)

# Hashtags used outside Canada too: matching them needs the disambiguation/geo check.
GLOBAL_TAGS = {"rmhc", "mchappyday", "ronaldmcdonaldhouse", "campday", "sickkids", "miracletreatday"}

CMN_CANADIAN_CONTEXT = ["CHEO", "Janeway", "BC Children's", "Stollery", "Alberta Children's", "Jim Pattison",
                        "McMaster Children", "London Health Sciences", "Children's Health Foundation", "IWK",
                        "Montreal Children's", "Sainte-Justine", "Children's Hospital Foundation of Manitoba",
                        "SickKids", "Walmart Canada", "Dairy Queen Canada", "DQ Canada", "Marriott Canada",
                        "Shoppers Drug Mart", "Shoppers"]

OWNED_STEMS = {
    "rmhc": ["rmhc", "ronaldmcdonaldhouse", "manoirronald", "rmhcanada"],
    "sickkids": ["sickkids"],
    "makeawish": ["makeawishcanada", "makeawishca", "faisunvoeu", "makeawishbc", "makeawishswo", "makeawishnab"],
    "unicef": ["unicefcanada", "unicef_canada"],
    "timscamps": ["timscamps", "timhortonsfoundation"],
    "khp": ["kidshelpphone", "jeunessejecoute"],
    "cmn": ["cmncanada", "cmnhospitals", "childrensmiraclenetwork"],
}
# Brand chapter accounts confirmed Canadian from the collected data (SCO = South Central Ontario, BCY = BC & Yukon,
# SK = Saskatchewan). Only these and the spec handles bypass the geo rule; other owned-looking accounts
# (e.g. US RMHC chapters) must still show a Canadian signal.
CANADIAN_ACCOUNTS = {"ronaldmcdonaldhouse_can", "ronaldmcdonaldhousecanada", "ronaldmcdonaldhousemaritimes",
                     "ronaldmcdonaldhouse_sco", "ronaldmcdonaldhousesco", "ronaldmcdonaldhousebcy", "ronaldmcdonaldhousesk",
                     "ronaldmcdonaldhousetoronto", "ronaldmcdonaldhouseottawa", "makeawish_canada", "makeawish.ca",
                     "makeawishca", "makeawishcanada", "cmncanada"}

PARTNER_STEMS = {
    "rmhc": ["mcdonalds"],
    "timscamps": ["timhortons"],
    "cmn": ["dairyqueen", "dqcanada", "walmart", "marriott", "shoppersdrugmart", "costco"],
    "khp": ["bellletstalk", "letstalk"],
}


def _uniq(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


def phrases(b):
    return _uniq(b["exact_phrases"] + b.get("french_phrases", []))


def handles(b):
    h = []
    for v in b.get("handles", {}).values():
        h += v
    return _uniq([x for x in h if x])


def is_canada_specific(term):
    return bool(CANADA_MARKERS.search(term))


def norm(s):
    """lowercase, unify apostrophes, strip accents, hyphens->space, collapse spaces"""
    if not s:
        return ""
    s = s.replace("œ", "oe").replace("Œ", "oe").replace("’", "'").replace("‘", "'")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[-‐–—_]", " ", s)
    s = re.sub(r"[,]", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _drop_supersets(terms):
    """Remove a phrase from the search if a shorter search phrase is contained in it (word-wise)."""
    keep = []
    for t in terms:
        nt = norm(t.strip('"'))
        if any(o != t and norm(o.strip('"')) != nt and re.search(r"\b" + re.escape(norm(o.strip('"'))) + r"\b", nt) for o in terms):
            continue
        if any(norm(k.strip('"')) == nt for k in keep):
            continue
        keep.append(t)
    return keep


def x_query_parts(bid):
    """Return (canada_specific_terms, generic_terms) for the X query."""
    b = BRANDS[bid]
    ph = phrases(b) + GENERIC_EXTRA.get(bid, [])
    geo = b["needs_geo_filter"]
    spec, gen = [], []
    for p in ph:
        (spec if (not geo or is_canada_specific(p)) else gen).append(p)
    spec, gen = _drop_supersets(spec), _drop_supersets(gen)
    # in a geo brand, a Canada-specific phrase that contains a generic one is already covered
    # only if the geo clause catches it; keep it in spec unless it contains "Canada" and a generic term.
    spec_q = [f'"{p}"' if " " in p or "-" in p or "'" in p else p for p in spec]
    gen_q = [f'"{p}"' if " " in p or "-" in p or "'" in p else p for p in gen]
    for t in b.get("hashtags", []):
        tag = "#" + t
        if geo and (t.lower() in GLOBAL_TAGS or not is_canada_specific(t)):
            gen_q.append(tag)
        else:
            spec_q.append(tag)
    for h in b.get("handles", {}).get("x", []):
        spec_q += ["@" + h, "from:" + h]
    return _uniq(spec_q), _uniq(gen_q)


def x_queries(bid, since_ts, until_ts, maxlen=480):
    spec, gen = x_query_parts(bid)
    tail = f" since_time:{since_ts} until_time:{until_ts} -filter:retweets"
    geo = "(" + " OR ".join(GEO_QUERY_TERMS) + ")"
    blocks = []
    if gen:
        blocks.append(("gen", gen))
    blocks.append(("spec", spec))
    queries = []
    for kind, terms in blocks:
        # split terms into chunks so each query fits maxlen
        chunk = []
        for t in terms:
            trial = chunk + [t]
            q = "(" + " OR ".join(trial) + ")" + (" " + geo if kind == "gen" else "") + tail
            if len(q) > maxlen and chunk:
                queries.append(_mk(chunk, kind, geo, tail)); chunk = [t]
            else:
                chunk = trial
        if chunk:
            queries.append(_mk(chunk, kind, geo, tail))
    return queries


def _mk(chunk, kind, geo, tail):
    return "(" + " OR ".join(chunk) + ")" + (" " + geo if kind == "gen" else "") + tail


def keyword_terms(bid):
    """Plain keyword list for platforms without OR/phrase support (TikTok, Threads, YouTube):
    the brand's main English name + main French name (if different) + the primary brand hashtag word."""
    b = BRANDS[bid]
    main = {"rmhc": ["Ronald McDonald House", "Manoir Ronald McDonald"],
            "sickkids": ["SickKids"],
            "makeawish": ["Make-A-Wish Canada", "Fais-un-Vœu"],
            "unicef": ["UNICEF Canada"],
            "timscamps": ["Tims Camps", "Tim Hortons Foundation Camps"],
            "khp": ["Kids Help Phone", "Jeunesse, J'écoute"],
            "cmn": ["Children's Miracle Network", "Miracle Treat Day"]}
    return main[bid]


# ---------------- classifier ----------------
FULL_GEO = [norm(t) for t in SPEC["canada_geo_terms"]]
FULL_GEO_RE = re.compile(r"\b(" + "|".join(re.escape(t) for t in sorted(FULL_GEO, key=len, reverse=True)) + r")\b")
CMN_CTX_RE = re.compile(r"\b(" + "|".join(re.escape(norm(t)) for t in CMN_CANADIAN_CONTEXT) + r")\b")
# US-chapter signals are not used to drop; a Canadian signal is required regardless.

RESOURCE_FOOTER_RE = re.compile(r"686868|668.?6868|text connect|call or text|if you or someone you know|"
                                r"9-8-8|\b988\b|need to talk|support is available", re.I)


def _phrase_re(p):
    return re.compile(r"(?<![a-z0-9])" + re.escape(norm(p)) + r"(?![a-z0-9])")


_BRAND_RES = {}
for _bid, _b in BRANDS.items():
    pats = []
    for p in phrases(_b):
        pats.append((p, _phrase_re(p)))
    for t in _b.get("hashtags", []):
        pats.append(("#" + t, re.compile(r"#" + re.escape(norm(t).replace(" ", "")) + r"(?![a-z0-9])")))
    for h in handles(_b):
        pats.append(("@" + h, re.compile(r"@" + re.escape(norm(h)) + r"(?![a-z0-9])")))
    _BRAND_RES[_bid] = pats

SICKKIDS_RE = re.compile(r"(?<![a-z0-9])sickkids(?![a-z0-9])|sick kids (foundation|hospital)|toronto sick kids|"
                         r"sick kids toronto|hospital for sick children|#sickkids(?![a-z0-9])|sickkids ?vs")
MAW_GENERIC_RE = re.compile(r"make-a-wish|make a wish foundation|\bMake A Wish\b|makeawish", re.I)
REVES_BRAND_RE = re.compile(r"R[êe]ves d['’]enfants")  # case-sensitive: brand is capitalised
TIM_RE = re.compile(r"\btim(s|'s)?\b|tim ?hortons|timmies|\btims\b", re.I)


def _textnorm_for_tags(text):
    # keep # and @ while normalising; hashtags/handles lose internal hyphens/underscores
    t = norm(text)
    return t


def classify(bid, text, author="", author_name="", platform=""):
    """Return dict(match: str|None, geo_ok: bool, reason: str|None, mention_type: str).
    match is the first matched phrase/hashtag/handle, or 'author' when only the author is the brand."""
    b = BRANDS[bid]
    raw = text or ""
    t = _textnorm_for_tags(raw)
    a = (author or "").lower().lstrip("@")
    an = norm(author_name or "")
    owned = any(a == h.lower() for h in handles(b)) or any(s in a.replace("_", "").replace(".", "") for s in OWNED_STEMS[bid])
    partner = (not owned) and any(s in a.replace("_", "").replace(".", "") for s in PARTNER_STEMS.get(bid, []))

    match = None
    if bid == "sickkids":
        m = SICKKIDS_RE.search(t)
        if m:
            match = m.group(0)
        else:
            for label, rx in _BRAND_RES[bid]:
                if label.startswith("@") and rx.search(t):
                    match = label; break
    else:
        for label, rx in _BRAND_RES[bid]:
            if rx.search(t):
                match = label; break
        if not match and bid == "makeawish":
            m = MAW_GENERIC_RE.search(raw)
            if m:
                match = "Make-A-Wish (generic)"
    if not match and owned and any(a == h.lower() for h in handles(b)):
        match = "author"  # brand's own account post that does not repeat its name

    if not match:
        return {"match": None, "geo_ok": False, "reason": "no_phrase_match", "mention_type": ""}

    # brand-specific disambiguation
    if bid == "timscamps" and match.lower() in ("#campday", "jour des camps") and not TIM_RE.search(raw):
        return {"match": match, "geo_ok": True, "reason": "disambiguation", "mention_type": ""}
    if bid == "makeawish" and match == "Rêves d'enfants" and not REVES_BRAND_RE.search(raw):
        # lower-case "rêves d'enfants" is ordinary French ("children's dreams"), not the brand name
        return {"match": match, "geo_ok": True, "reason": "disambiguation", "mention_type": ""}
    if bid == "khp" and match == "author":
        pass

    geo_ok = True
    if b["needs_geo_filter"]:
        canada_specific_match = match == "author" or (is_canada_specific(match) and match.lower().lstrip("#") not in GLOBAL_TAGS) \
            or match.startswith("@")
        geo_hit = bool(FULL_GEO_RE.search(t)) or bool(FULL_GEO_RE.search(an))
        uname_geo = any(g.replace(" ", "") in a for g in FULL_GEO if len(g.replace(" ", "")) >= 6)
        cmn_ctx = bid == "cmn" and bool(CMN_CTX_RE.search(t))
        known_ca = a in CANADIAN_ACCOUNTS or any(a == h.lower() for h in handles(b))
        geo_ok = bool(canada_specific_match or geo_hit or uname_geo or cmn_ctx or known_ca)
    if not geo_ok:
        return {"match": match, "geo_ok": False, "reason": "not_canada", "mention_type": ""}

    if platform == "news":
        mt = "news"
    elif owned:
        mt = "owned"
    elif partner:
        mt = "partner"
    elif bid == "khp" and RESOURCE_FOOTER_RE.search(raw):
        mt = "resource_footer"
    else:
        mt = "organic"
    return {"match": match, "geo_ok": geo_ok, "reason": None, "mention_type": mt}


if __name__ == "__main__":
    import calendar
    for bid in BRAND_IDS:
        s, e = PERIODS["2026-Q3"]
        for q in x_queries(bid, int(s.timestamp()), int(e.timestamp())):
            print(bid, len(q), q)
