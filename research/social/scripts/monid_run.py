"""Shared monid runner: logs every run, skips runs whose raw file exists, enforces a spend cap.

Usage from other scripts:
    from monid_run import run, spend_so_far
    out = run("anyapi", "/twitter.search", body={...}, raw_path=..., tag="x|rmhc|2026-Q3|1")
Returns the parsed run JSON (dict) or None if the run was skipped for budget.
"""
import json, os, shutil, subprocess, tempfile, time, datetime, re, threading
_LOCK = threading.Lock()

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # research/social
LOG = os.path.join(BASE, "run_log.jsonl")
START_BALANCE = 6.59
FLOOR = 1.60
SPEND_CAP = round(START_BALANCE - FLOOR, 2)  # 4.99

MONID = shutil.which("monid.cmd") or shutil.which("monid")
ENV = dict(os.environ, NO_COLOR="1", MSYS_NO_PATHCONV="1")


class BudgetExceeded(Exception):
    pass


def spend_so_far():
    total = 0.0
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    total += float(json.loads(line).get("cost") or 0)
    return total


def balance():
    p = subprocess.run([MONID, "balance"], capture_output=True, text=True, encoding="utf-8", env=ENV)
    m = re.search(r"\$([0-9.]+)", p.stdout)
    return float(m.group(1)) if m else None


def _count_items(out):
    if not isinstance(out, dict):
        return None
    d = out.get("data", out)
    if isinstance(d, dict):
        for k in ("items", "posts", "videos", "articles", "results", "search_item_list", "timeline"):
            if isinstance(d.get(k), list):
                return len(d[k])
        for v in d.values():
            if isinstance(v, list):
                return len(v)
    if isinstance(d, list):
        return len(d)
    return None


def _cost(res):
    c = (res.get("cost") or {}).get("value")
    if c is not None:
        return float(c)
    rc = ((res.get("billing") or {}).get("reportedCost")) or {}
    if rc.get("value") is not None:
        v = float(rc["value"])
        return v / 1e6 if rc.get("unit") == "MICRO_DOLLAR" else v
    if res.get("status") == "COMPLETED" and res.get("billedUnits"):
        return float(((res.get("price") or {}).get("amount") or {}).get("value") or 0) * float(res["billedUnits"])
    return 0.0


def _find_run_id(res):
    if res.get("runId"):
        return res["runId"]
    err = res.get("error")
    if isinstance(err, dict) and err.get("runId"):
        return err["runId"]
    m = re.search(r"01[0-9A-Z]{24}", json.dumps(res))
    return m.group(0) if m else None


def get_run(run_id):
    q = subprocess.run([MONID, "runs", "get", "-r", run_id, "-j"], capture_output=True, text=True, encoding="utf-8", env=ENV)
    try:
        return json.loads(q.stdout[q.stdout.index("{"):])
    except Exception:
        return {"status": None, "stdout": q.stdout[:500]}


def settle(res, max_tries=40):
    """Poll until the run is terminal. Rate-limit answers on the poll are retried with backoff."""
    status = res.get("status")
    run_id = _find_run_id(res)
    tries = 0
    while (status not in ("COMPLETED", "FAILED", "BLOCKED", "STOPPED", "TIMED_OUT")) and run_id and tries < max_tries:
        time.sleep(min(2 + tries, 10)); tries += 1
        r = get_run(run_id)
        if r.get("status"):
            res = r; status = r["status"]
    return res


def run(provider, endpoint, body=None, query=None, raw_path=None, tag="", max_cost=0.05, timeout_s=120, _retry=True):
    """Upstream HTTP errors (e.g. 502) come back as COMPLETED with no output. They are logged but never cached
    as a page (that would read as a false 'empty page'); the call is retried once, then returned as status HTTP_<code>."""
    if raw_path and os.path.exists(raw_path):
        with open(raw_path, encoding="utf-8") as f:
            return json.load(f)
    spent = spend_so_far()
    if spent + max_cost > SPEND_CAP:
        raise BudgetExceeded(f"spent {spent:.5f}; next run could exceed cap {SPEND_CAP}")
    cmd = [MONID, "run", "-p", provider, "-e", endpoint, "-w", str(timeout_s), "-j"]
    tmpfiles = []
    if body is not None:
        tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(body, tf, ensure_ascii=False); tf.close(); tmpfiles.append(tf.name)
        cmd += ["-f", tf.name]
    if query is not None:
        cmd += ["--query", json.dumps(query, ensure_ascii=False)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=ENV)
    for t in tmpfiles:
        os.unlink(t)
    txt = p.stdout.strip()
    try:
        res = json.loads(txt[txt.index("{"):])
    except Exception:
        res = {"status": "PARSE_ERROR", "stdout": txt[:2000], "stderr": p.stderr[:2000]}
    res = settle(res)
    status = res.get("status")
    http = (res.get("providerResponse") or {}).get("httpStatus")
    if status == "COMPLETED" and http not in (200, None):
        status = res["status"] = f"HTTP_{http}"
    cost = _cost(res)
    out = res.get("output")
    n = _count_items(out)
    entry = {
        "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "tag": tag, "provider": provider, "endpoint": endpoint,
        "input": {"body": body, "query": query}, "status": status,
        "http": (res.get("providerResponse") or {}).get("httpStatus"),
        "cost": cost, "item_count": n, "run_id": res.get("runId"),
        "raw_path": os.path.relpath(raw_path, BASE) if raw_path else None,
    }
    if status != "COMPLETED":
        entry["error"] = (json.dumps(res.get("error") or res.get("controls") or res.get("stdout") or "")[:500])
    with _LOCK:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    if status == "BLOCKED":
        raise BudgetExceeded("run BLOCKED by workspace control: " + json.dumps(res.get("controls"))[:500])
    if str(status).startswith("HTTP_") and _retry:
        time.sleep(5)
        return run(provider, endpoint, body, query, raw_path, tag + "|retry", max_cost, timeout_s, _retry=False)
    if raw_path and status == "COMPLETED":
        os.makedirs(os.path.dirname(raw_path), exist_ok=True)
        with open(raw_path, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
    return res
