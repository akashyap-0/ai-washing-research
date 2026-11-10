"""Audit saved secondary transcripts against their source pages (found 2026-11-04: an agent's stockanalysis.com
extraction had dropped 46 of 124 paragraphs from BMY 2026 Q1, so 'complete' files can be incomplete).

For each results row with outcome new_complete whose source_url is on the chosen host:
  re-read the source page (cache first, else one polite request), extract its paragraphs with the validated
  extractor, and measure how many source paragraphs appear in the saved file (whitespace-normalised containment).
  coverage >= 0.98 -> ok. Otherwise the saved file is defective: a corrected file is written next to it
  (<name>_refetch.md, never overwriting) when the page passes the completeness checks, the results row is pointed to
  it with a history entry, and the old file is listed in integrity_dispositions via audit_secondary.csv.
--sample-per-firm N audits only N files per firm (enough to catch a per-agent extractor bug), else all.
Writes sp493/coverage/audit_secondary.csv (appends) and recovery_log.csv rows.
Usage: python sp493/full_coverage/audit_secondary.py --host stockanalysis.com [--sample-per-firm 1]
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402

ROOT = ft.ROOT
PH = "recovery-audit"
OUT = ROOT / "sp493" / "coverage" / "audit_secondary.csv"
FIELDS = ["ticker", "calendar_year", "calendar_quarter", "file", "source_url", "http_status", "source_paragraphs",
          "found_in_file", "coverage", "source_words", "file_words", "verdict", "replacement_file", "date"]
U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def source_paras(host, page):
    if "stockanalysis" in host:
        d = ft.extract_stockanalysis(page)
        return d, [p for _, _, ps in d["turns"] for p in ps], ft.render_stockanalysis(d["turns"]) if d["turns"] else ""
    if "marketbeat" in host:
        d = ft.extract_marketbeat(page) or {"turns": []}
        return d, [p for _, _, _, ps in d["turns"] for p in ps], ft.render_marketbeat(d["turns"]) if d["turns"] else ""
    if "roic" in host:
        d = ft.extract_roic(page)
        return d, [p for _, ps in d["turns"] for p in ps], ft.render_roic(d["turns"]) if d["turns"] else ""
    raise ValueError(host)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True)
    ap.add_argument("--sample-per-firm", type=int, default=0)
    ap.add_argument("--tickers", default="", help="comma-separated tickers to audit in full (default: all firms)")
    a = ap.parse_args()
    seen = set()
    if OUT.exists():
        seen = {r["file"] for r in csv.DictReader(open(OUT, encoding="utf-8")) if r["http_status"] == "200"}  # refused fetches are re-audited later
    todo = defaultdict(list)
    for p in sorted(ft.RESULTS.glob("*.json")):
        for o in json.loads(p.read_text(encoding="utf-8")):
            if o.get("outcome") == "new_complete" and a.host in (o.get("source_url") or "") and o.get("file"):
                todo[p.stem].append(o)
    new = not OUT.exists()
    for tk, rows in sorted(todo.items()):
        if a.tickers and tk not in a.tickers.split(","):
            continue
        rows = rows[:a.sample_per_firm] if a.sample_per_firm else rows
        for o in rows:
            f = o["file"]
            if f in seen or not (ROOT / f).exists():
                continue
            url = o["source_url"].split("#")[0]
            st, page, _ = ft.cached_get(url)
            if st in (-1, 403, 429, 503):   # host refused: log it, never judge from it, stop asking that host
                ft.log_attempt(PH, tk, o["calendar_year"], str(o["calendar_quarter"]).lstrip("Q"), "audit saved file against source", url, st, "not audited (host refused)", f, "")
                if urlparse(url).netloc in ft.BLOCKED_HOSTS:
                    print("host refused; stopping audit", flush=True)
                    return
                continue
            d, paras, body = source_paras(urlparse(url).netloc, page) if st == 200 else ({}, [], "")
            saved = norm((ROOT / f).read_text(encoding="utf-8", errors="replace").partition("\n---\n")[2])
            found = sum(1 for x in paras if norm(x)[:300] in saved)
            cov = found / len(paras) if paras else 0
            y, q = o["calendar_year"], int(str(o["calendar_quarter"]).lstrip("Q"))
            verdict, repl = "ok", ""
            if not paras:
                verdict = "source page has no transcript now (not judged)"
            elif cov < 0.98:
                qc = ft.quality(body, [U[tk]["security"].split()[0].lower()])
                if qc["ok"] and qc["qa"] and qc["opening"]:
                    repl = re.sub(r"\.md$", "_refetch.md", f)
                    if not (ROOT / repl).exists():
                        head = (ROOT / f).read_text(encoding="utf-8", errors="replace").partition("\n---\n")[0]
                        head = re.sub(r"(?m)^Retrieval date:.*$", f"Retrieval date: {ft.cache_meta(url).get('retrieved', '')[:10]}", head)
                        head += (f"\nRe-extraction note: the earlier file {Path(f).name} held only {found} of "
                                 f"{len(paras)} source paragraphs; this file is a fresh extraction of the same page "
                                 "by audit_secondary.py (wording unmodified; raw page bytes under cache/sp493_sources/pages/)")
                        (ROOT / repl).write_text(head + "\n---\n" + body, encoding="utf-8", newline="\n")
                    verdict = "defective_replaced"
                    ft.update_result(tk, y, q, f"saved file held {found}/{len(paras)} source paragraphs "
                                     f"(coverage {cov:.2f}); replaced by a fresh extraction", PH, file=repl,
                                     add_searches=[f"2026-11-04 audit: {url} re-extracted ({qc['words']} words)"])
                else:
                    verdict = "defective_no_replacement"
                    ft.update_result(tk, y, q, f"saved file held {found}/{len(paras)} source paragraphs and the page "
                                     f"no longer passes completeness checks {qc}", PH, outcome="requires_review",
                                     transcript_quality="none")
            ft.log_attempt(PH, tk, y, q, "audit saved file against source", url, st, verdict, repl or f,
                           f"{found}/{len(paras)} paragraphs, coverage {cov:.2f}")
            row = {"ticker": tk, "calendar_year": y, "calendar_quarter": q, "file": f, "source_url": url,
                   "http_status": st, "source_paragraphs": len(paras), "found_in_file": found, "coverage": round(cov, 3),
                   "source_words": len(body.split()), "file_words": len(saved.split()), "verdict": verdict,
                   "replacement_file": repl, "date": "2026-11-04"}
            with open(OUT, "a", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
                if new:
                    w.writeheader()
                    new = False
                w.writerow(row)
            print(tk, y, q, verdict, f"{found}/{len(paras)}", flush=True)


if __name__ == "__main__":
    main()
