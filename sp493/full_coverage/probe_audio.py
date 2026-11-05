"""Recovery phase 2, step 1: classify the official recording behind every audio_available slot (no download).

For each slot's audio_url: HEAD (falling back to a 2 KB ranged GET) with the project user agent, >= 5 s per host.
  direct_media      openly served audio/video file (Content-Type audio/* or video/*, or a media extension) -> transcribe
  player_page       an HTML webcast page; checked for a registration form (name/email fields) and for a
                    plainly linked media file. A registration-gated webcast is not used (no form is ever submitted).
  unavailable       4xx/5xx or network error
Writes sp493/coverage/audio_probe.csv and logs every probe in recovery_log.csv.
Usage: python sp493/full_coverage/probe_audio.py
"""
import csv
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402

ROOT = ft.ROOT
OUT = ROOT / "sp493" / "coverage" / "audio_probe.csv"
MEDIA_EXT = re.compile(r"\.(mp3|mp4|m4a|wav|aac|m4v|mov|webm)(\?|$)", re.I)
_last = {}


def head(url):
    host = urlparse(url).netloc
    wait = ft.DELAY - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()
    for method, extra in (("HEAD", {}), ("GET", {"Range": "bytes=0-2047"})):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": ft.UA, **extra})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.headers.get("Content-Type", ""), r.headers.get("Content-Length", ""), r.geturl()
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return e.code, "", "", url
        except Exception as e:
            return 0, f"{type(e).__name__}", "", url
    return 0, "", "", url


rows = []
L = [r for r in csv.DictReader(open(ROOT / "sp493/coverage/full_transcript_coverage.csv", encoding="utf-8"))
     if r["coverage_status"] == "audio_available"]
done = {}
if OUT.exists():
    done = {(r["ticker"], r["calendar_year"], r["calendar_quarter"]): r for r in csv.DictReader(open(OUT, encoding="utf-8"))}
for r in L:
    k = (r["ticker"], r["calendar_year"], r["calendar_quarter"])
    if k in done:
        rows.append(done[k])
        continue
    url = r["audio_url"]
    st, ctype, clen, final = head(url)
    kind, media, note = "unavailable", "", ""
    if st in (200, 206):
        if ctype.startswith(("audio/", "video/")) or (MEDIA_EXT.search(urlparse(final).path) and "html" not in ctype):
            kind, media = "direct_media", final
        else:
            s2, page, _ = ft.polite_get(url)
            low = page.lower()
            reg = bool(re.search(r'type="email"|name="email"|registration|register to view|first ?name', low))
            links = [urljoin(final, m) for m in re.findall(r'["\'](https?://[^"\']+\.(?:mp3|mp4|m4a|wav))["\']', page)]
            if links and not reg:
                kind, media, note = "player_page_with_media_link", links[0], f"{len(links)} media link(s) in page HTML"
            else:
                kind = "player_page_registration" if reg else "player_page_no_media"
                note = "registration form present; not submitted" if reg else "no openly linked media file in page HTML"
    rows.append({"ticker": r["ticker"], "calendar_year": r["calendar_year"], "calendar_quarter": r["calendar_quarter"],
                 "fiscal_period_label": r["fiscal_period_label"], "call_date": r["call_date"], "audio_url": url,
                 "http_status": st, "content_type": ctype, "content_length": clen, "kind": kind, "media_url": media,
                 "note": note, "probed": time.strftime("%Y-%m-%d")})
    ft.log_attempt("recovery-2", r["ticker"], r["calendar_year"], r["calendar_quarter"], "probe official recording", url,
                   st, kind, "", f"{ctype} {clen} {note}".strip())
    with open(OUT, "w", newline="", encoding="utf-8") as f:   # rewrite after each probe so a stop loses nothing
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
print({k: sum(r["kind"] == k for r in rows) for k in sorted({r["kind"] for r in rows})})
