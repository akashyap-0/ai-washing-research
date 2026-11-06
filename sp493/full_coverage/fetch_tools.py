"""Shared fetch and extraction helpers for the post-reconciliation recovery phases (2026-11-04 onward).

polite_get   one request at a time, >= 5 s between requests to the same host, descriptive user agent, no login,
             no cookies; the raw response bytes are kept under cache/sp493_sources/pages/ (gitignored) so the saved
             text can always be checked against the source bytes.
extract_*    turn a publisher page into speaker turns without changing wording (HTML entities decoded; whitespace
             inside a paragraph collapsed; nothing else touched).
write_new    writes a transcript file with the project's metadata header and refuses to overwrite anything.
MarketBeat, ROIC and stockanalysis.com are used under the user's 2026-11-04 decision (polite automated access).
"""
import gzip
import hashlib
import html
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent.parent
CACHE = ROOT / "cache" / "sp493_sources" / "pages"
UA = "gtown-research-bot/1.0 (academic research; Georgetown student project)"
DELAY = 5.0
_last = {}
REFUSAL = {403, 429, 503}
BLOCKED_HOSTS = {}   # host -> refusal status seen this run
_refused = {}


def polite_get(url, timeout=60, binary=False):
    """Return (status, text-or-bytes, cache_path). Never retries past an error page; never sends credentials."""
    host = urlparse(url).netloc
    if host in BLOCKED_HOSTS:   # the host refused us earlier in this run: send nothing more to it
        return -1, f"not requested: {host} returned {BLOCKED_HOSTS[host]} earlier in this run (backing off)", None
    wait = DELAY - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            status, data, final = r.status, r.read(), r.geturl()
    except urllib.error.HTTPError as e:
        status, data, final = e.code, e.read() or b"", url
    except Exception as e:  # network error: report, do not retry
        return 0, f"{type(e).__name__}: {e}", None
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    d = CACHE / host
    d.mkdir(parents=True, exist_ok=True)
    cp = d / f"{key}.bin.gz"
    cp.write_bytes(gzip.compress(data))
    (d / f"{key}.json").write_text(json.dumps({"url": url, "final_url": final, "status": status, "bytes": len(data),
                                                "sha256": hashlib.sha256(data).hexdigest(),
                                                "retrieved": time.strftime("%Y-%m-%d %H:%M:%S")}), encoding="utf-8")
    # circuit breaker (added 2026-11-05 after MarketBeat began answering 403 mid-sweep): two refusals in a row from
    # a host (403 / 429 / 503) stop all further requests to it for the rest of the process. Never retried around.
    if status in REFUSAL:
        _refused[host] = _refused.get(host, 0) + 1
        if _refused[host] >= 2 or status == 429:
            BLOCKED_HOSTS[host] = status
            print(f"[fetch_tools] {host} returned {status}; no further requests to it in this run", flush=True)
    else:
        _refused[host] = 0
    if binary:
        return status, data, cp
    return status, data.decode("utf-8", errors="replace"), cp


def cached_get(url, binary=False):
    """The cached response for url if one was already fetched (no new request), else polite_get."""
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    d = CACHE / urlparse(url).netloc
    meta = json.loads((d / f"{key}.json").read_text(encoding="utf-8")) if (d / f"{key}.json").exists() else None
    if meta and meta["status"] not in REFUSAL:   # a cached refusal is not the page: ask again (breaker permitting)
        data = gzip.decompress((d / f"{key}.bin.gz").read_bytes())
        return meta["status"], data if binary else data.decode("utf-8", errors="replace"), d / f"{key}.bin.gz"
    return polite_get(url, binary=binary)


def cache_meta(url):
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    p = CACHE / urlparse(url).netloc / f"{key}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


# ---------------------------------------------------------------- audit trail
RESULTS = ROOT / "sp493" / "full_coverage" / "results"
RECOVERY_LOG = ROOT / "sp493" / "coverage" / "recovery_log.csv"
LOG_FIELDS = ["date", "phase", "ticker", "calendar_year", "calendar_quarter", "action", "url", "http_status",
              "outcome", "file", "note"]


class _Lock:
    """Cross-process lock (exclusive lock file) so parallel recovery jobs never interleave writes."""
    path = ROOT / "cache" / "sp493_sources" / ".results.lock"

    def __enter__(self):
        import os
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(6000):
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                time.sleep(0.05)
        raise TimeoutError("results lock held for 5 minutes")

    def __exit__(self, *a):
        import os
        os.close(self.fd)
        os.remove(self.path)


def log_attempt(*a, **k):
    with _Lock():
        _log_attempt(*a, **k)


def update_result(*a, **k):
    with _Lock():
        return _update_result(*a, **k)


def _log_attempt(phase, tk, y, q, action, url="", http_status="", outcome="", file="", note=""):
    """Append one row per source checked or status changed (never rewritten)."""
    import csv
    new = not RECOVERY_LOG.exists()
    with open(RECOVERY_LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({"date": time.strftime("%Y-%m-%d"), "phase": phase, "ticker": tk, "calendar_year": y,
                    "calendar_quarter": q, "action": action, "url": url, "http_status": http_status,
                    "outcome": outcome, "file": file, "note": note})


def _update_result(tk, y, q, reason, phase, **fields):
    """Change one results-log row (creating it if the slot had none) and append the previous values to its
    'history' list. Returns False if the row already has these values (idempotent)."""
    p = RESULTS / f"{tk}.json"
    rows = json.loads(p.read_text(encoding="utf-8"))
    o = next((r for r in rows if r.get("calendar_year") == y and str(r.get("calendar_quarter")).lstrip("Q") == str(q)), None)
    if o is None:
        o = {"calendar_year": y, "calendar_quarter": q, "fiscal_period_label": "", "call_date": "", "outcome": "",
             "transcript_quality": "none", "file": "", "source_publisher": "", "source_url": "", "audio_url": "",
             "tos_note": "", "searches": []}
        rows.append(o)
    extra = fields.pop("add_searches", [])
    if all(o.get(k) == v for k, v in fields.items()):
        return False
    o.setdefault("history", []).append({"date": time.strftime("%Y-%m-%d"), "phase": phase,
                                        "previous_outcome": o.get("outcome", ""),
                                        "previous_transcript_quality": o.get("transcript_quality", ""),
                                        "previous_file": o.get("file", ""), "reason": reason})
    o.update(fields)
    o["searches"] = list(o.get("searches") or []) + [s for s in extra if s not in (o.get("searches") or [])]
    p.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def _text(fragment):
    t = re.sub(r"<!--.*?-->", "", fragment, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def extract_marketbeat(page):
    """MarketBeat earnings-report page -> dict(title, provider, date_text, turns=[(speaker, role, ts, [paras])])."""
    i = page.find('id="transcriptPresentation"')
    if i < 0:
        return None
    end = page.find("</article>", i)
    seg = page[i:end if end > 0 else len(page)]
    title = _text((re.search(r'id="transcript"><h3>(.*?)</h3>', page) or [None, ""])[1])
    provider = _text((re.search(r'<div class="font-small font-weight-bold">(Provided by [^<]*)</div>', page) or [None, ""])[1])
    date_text = _text((re.search(r'Provided by [^<]*</div><div class="d-block c-gray-8 font-smaller">([^<]*)<', page) or [None, ""])[1])
    turns = []
    for sec in re.findall(r'<section class="transcript-line-(?:left|right)[^"]*">(.*?)</section>', seg, re.S):
        head = re.search(r'<div class="font-weight-bold">(.*?)<time datetime="([^"]*)"', sec, re.S)
        if not head:
            continue
        name_html = head.group(1)
        role = _text((re.search(r'<div class="secondary-title[^"]*">(.*?)</div>', name_html, re.S) or [None, ""])[1])
        name = _text(re.sub(r'<div class="secondary-title.*', "", name_html, flags=re.S))
        paras = [_text(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", sec, re.S)]
        turns.append((name, role, head.group(2), [p for p in paras if p]))
    return {"title": title, "provider": provider, "date_text": date_text, "turns": turns}


def render_marketbeat(turns):
    out = []
    for name, role, ts, paras in turns:
        out.append(f"{name}{', ' + role if role else ''} [{ts}]")
        out.append("\n\n".join(paras))
        out.append("")
    return "\n".join(out).strip() + "\n"


def extract_roic(page):
    """ROIC transcript page -> dict(title, turns=[(speaker, [paras])])."""
    title = _text((re.search(r"<title>(.*?)</title>", page, re.S) or [None, ""])[1])
    turns = []
    blocks = re.split(r'data-cy="transcripts_call_message"', page)[1:]
    for b in blocks:
        sp = re.search(r'data-transcript-speaker-name="true"[^>]*>(.*?)</p>', b, re.S)
        span = re.search(r'<span class="[^"]*\btext-2sm\b[^"]*">(.*?)</span>', b[sp.end():], re.S) if sp else None
        if not sp or not span:
            continue
        paras = [_text(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", span.group(1), re.S)]
        turns.append((_text(sp.group(1)), [p for p in paras if p]))
    return {"title": title, "turns": turns}


def render_roic(turns):
    return "\n".join(f"{name}\n" + "\n\n".join(paras) + "\n" for name, paras in turns).strip() + "\n"


def extract_stockanalysis(page):
    """stockanalysis.com transcript page -> dict(title, event_date, event_title, turns=[(speaker, role, [paras])])."""
    title = _text((re.search(r"<title>(.*?)</title>", page, re.S) or [None, ""])[1])
    ev = re.search(r'eventDate:"(\d{4}-\d\d-\d\d)",eventTitle:"([^"]*)"', page)
    i = page.find('id="transcript-panel-full"')
    turns = []
    if i >= 0:
        seg = page[i:]
        for b in re.split(r'<div class="border-t border-sharp pt-5[^"]*">', seg)[1:]:
            sp = re.search(r'<div class="text-lg font-bold[^"]*">(.*?)</div>', b, re.S)
            if not sp:
                continue
            role = _text((re.search(r'<div class="text-sm italic text-muted">(.*?)</div>', b, re.S) or [None, ""])[1])
            paras = [_text(p) for p in re.findall(r'<p class="text-default[^"]*">(.*?)</p>', b, re.S)]
            turns.append((_text(sp.group(1)), role, [p for p in paras if p]))
    return {"title": title, "event_date": ev.group(1) if ev else "", "event_title": ev.group(2) if ev else "",
            "turns": turns}


def render_stockanalysis(turns):
    return "\n".join(f"{n}{', ' + r if r else ''}\n" + "\n\n".join(ps) + "\n" for n, r, ps in turns).strip() + "\n"


HEADER_KEYS = ["Company", "Ticker", "CIK", "Fiscal period reported", "Calendar quarter assigned", "Call date",
               "IPO date", "Source tier", "Source publisher", "Source URL", "Retrieval date", "Text type", "Limitation"]


def write_new(path, meta, body):
    """Write header + '---' + body. Refuses to overwrite an existing file (raw files are never replaced)."""
    p = ROOT / path
    if p.exists():
        raise FileExistsError(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    head = "\n".join(f"{k}: {meta[k]}" for k in HEADER_KEYS if meta.get(k) is not None)
    p.write_text(head + "\n---\n" + body, encoding="utf-8", newline="\n")
    return path


def quality(body, names, min_words=1500):
    """Basic checks shared with integrity_check.py: length, company named, Q&A present, opening present."""
    low = body.lower()
    words = len(body.split())
    return {"words": words, "named": any(n in low for n in names),
            "qa": bool(re.search(r"question[- ]and[- ]answer|first question|next question|\[operator instructions\]|ask a question|your line is (now )?open|from the line of", low)),
            "opening": bool(re.search(r"welcome|good (morning|afternoon|day|evening)|thank you for (joining|standing by)|thanks for joining|thank you all for joining", low[:4000])),
            "ok": words >= min_words}
