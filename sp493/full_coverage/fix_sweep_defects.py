"""Fix defects found by integrity_check.py after the first part of the recovery-3 sweep (2026-11-04).

1. Exact duplicates (MS x22, WTW x22): the full sweep started before it skipped slots already resolved by the test run
   on those two firms, so it fetched them again and wrote byte-identical copies (*_roic.md / *_marketbeat.md). Each
   slot is pointed back to the original file and the copy is moved to quarantine/ (never deleted).
2. Wrong company (ROIC page serves another firm's call): CMI 2021 Q4 (a Meritor call) and WST 2023 Q3 (a Westrock
   Coffee call). The file is quarantined, the slot returns to its previous status, and the URL goes on
   rejected_source_urls.csv so the sweep never accepts it again.
Every change is logged in recovery_log.csv and kept in the results-row history; quarantine reasons are appended to
integrity_exceptions.csv. Idempotent. Usage: python sp493/full_coverage/fix_sweep_defects.py
"""
import csv
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402
import integrity_check as ic  # noqa: E402

ROOT = ft.ROOT
FC = ROOT / "sp493" / "full_coverage"
PH = "recovery-3-fix"
EXC = FC / "integrity_exceptions.csv"
BLOCK = FC / "rejected_source_urls.csv"
WRONG = {("CMI", 2021, 4): "ROIC page carries the Meritor Inc. Q1 FY2022 call, not Cummins",
         ("WST", 2023, 3): "ROIC page carries the Westrock Coffee Q3 2023 call, not West Pharmaceutical Services"}


def quarantine(rel, problem):
    src = ROOT / rel
    dst = FC / "quarantine" / Path(rel).name
    if src.exists() and not dst.exists():
        shutil.move(str(src), str(dst))
    known = {r["file"] for r in csv.DictReader(open(EXC, encoding="utf-8"))}
    if rel not in known:
        with open(EXC, "a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerow([rel, problem, "quarantined (recovery-3 fix)"])


def row(tk, y, q):
    for o in json.loads((ft.RESULTS / f"{tk}.json").read_text(encoding="utf-8")):
        if o.get("calendar_year") == y and str(o.get("calendar_quarter")).lstrip("Q") == str(q):
            return o


os.chdir(ROOT)
_, dups, _ = ic.check()
for group in dups:
    orig = min(group, key=len)                                   # the name without the _roic/_marketbeat suffix
    for dup in group:
        if dup == orig:
            continue
        tk = ic.BY_FOLDER.get(dup.split("/")[4], dup.split("/")[4].upper())
        h = (ROOT / orig).read_text(encoding="utf-8").partition("\n---\n")[0]
        y, q = map(int, re.search(r"Calendar quarter assigned: (\d{4}) Q(\d)", h).groups())
        o = row(tk, y, q)
        if o and o.get("file") == dup:
            ft.update_result(tk, y, q, f"{Path(dup).name} is a byte-identical copy written by a repeated sweep run; "
                             f"slot points back to {Path(orig).name}", PH, file=orig)
        quarantine(dup, f"exact duplicate of {orig} (same body; written by a repeated sweep run)")
        ft.log_attempt(PH, tk, y, q, "quarantine exact duplicate", "", "", "new_complete", orig,
                       f"{Path(dup).name} moved to quarantine/")

new = not BLOCK.exists()
blocked = set() if new else {r["url"] for r in csv.DictReader(open(BLOCK, encoding="utf-8"))}
for (tk, y, q), why in WRONG.items():
    o = row(tk, y, q)
    f, url = o.get("file", ""), o.get("source_url", "")
    if o.get("outcome") == "new_complete" and "roic.ai" in url:
        prev = next((h["previous_outcome"] for h in reversed(o.get("history", [])) if h["phase"] == "recovery-3"),
                    "unavailable_online")
        quarantine(f, f"text is another company: {why}")
        ft.update_result(tk, y, q, f"wrong company: {why}; file quarantined, status restored", PH, outcome=prev,
                         transcript_quality="none", file="", quarantined_file=f"sp493/full_coverage/quarantine/{Path(f).name}",
                         add_searches=[f"{url}: rejected 2026-11-04, {why}"])
        ft.log_attempt(PH, tk, y, q, "quarantine wrong-company file", url, 200, prev, f, why)
    if url and url not in blocked:
        with open(BLOCK, "a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            if new:
                w.writerow(["url", "ticker", "calendar_year", "calendar_quarter", "reason"])
                new = False
            w.writerow([url, tk, y, q, why])
        blocked.add(url)
print("done")
