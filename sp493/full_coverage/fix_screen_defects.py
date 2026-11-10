"""Fix defects found by the opening / LLM-text screen added to integrity_check.py on 2026-11-05.

The acceptance test used by the sweep (and by the earlier agent runs) counted a text as having an opening if
"good morning" etc. appeared anywhere in the first 4,000 characters, which analysts say in the Q&A. A stricter screen
(integrity_check.py: no call opening in the first 1,500 characters, or Q&A start in the first 600; and publisher LLM
instruction text anywhere in the body) found:

1. Text that starts mid-call or at the Q&A, counted complete -> partial_only (file kept as the partial record):
   AMGN 2025 Q4 (starts 52 min in, 1,953 words), AMGN 2026 Q2 (starts 33 min in), IRM 2025 Q1 (IR intro and start
   of CEO remarks missing), SNA 2025 Q1 (ROIC text starts at the Q&A, as the MarketBeat text did).
2. ROIC pages carrying a language model's transcription instructions inside the text (CBOE 2023 Q2, VST 2025 Q4):
   the published text is the output of the publisher's LLM post-processing, not a verifiable verbatim transcript.
   The file is quarantined (never deleted), the slot returns to its previous status, the URL is blocklisted.
Every change is logged in recovery_log.csv and kept in the results-row history. Idempotent.
Usage: python sp493/full_coverage/fix_screen_defects.py
"""
import csv
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402

ROOT = ft.ROOT
FC = ROOT / "sp493" / "full_coverage"
PH = "recovery-4-screen"
EXC = FC / "integrity_exceptions.csv"
BLOCK = FC / "rejected_source_urls.csv"
SV = "sp493/full_coverage/raw/secondary_verbatim"

PARTIAL = {
    ("AMGN", 2025, 4): "MarketBeat/Quartr text begins mid-Q&A at 00:52:27 (1,953 words); opening, prepared remarks and "
                       "most of the Q&A are missing",
    ("AMGN", 2026, 2): "MarketBeat/Quartr text begins mid-Q&A at about 00:32 (4,819 words); opening and prepared "
                       "remarks are missing",
    ("IRM", 2025, 1): "MarketBeat/Quartr text begins mid-way through the CEO's prepared remarks; operator and IR "
                      "introduction and the start of the CEO remarks are missing (Q&A complete)",
    ("SNA", 2025, 1): "ROIC text begins at the operator's Q&A hand-off, like the MarketBeat text already logged as "
                      "partial; prepared remarks are missing from both sources",
}
LLM = {
    ("CBOE", 2023, 2): "ROIC text contains a language model's transcription instructions ('Rules: - Identify speakers: "
                       "begin each speaking turn ...') inside the first speaker turn: publisher LLM output, not verbatim",
    ("VST", 2025, 4): "ROIC text contains a language model's reasoning and instructions ('{thought Let's double-check all "
                      "details ...') inside the operator turn: publisher LLM output, not verbatim",
}


def row(tk, y, q):
    for o in json.loads((ft.RESULTS / f"{tk}.json").read_text(encoding="utf-8")):
        if o.get("calendar_year") == y and str(o.get("calendar_quarter")).lstrip("Q") == str(q):
            return o


for (tk, y, q), why in PARTIAL.items():
    o = row(tk, y, q)
    if o.get("outcome") != "new_complete":
        continue
    ft.update_result(tk, y, q, f"stricter opening screen (2026-11-05): {why}; partial", PH, outcome="partial_only",
                     transcript_quality="partial")
    ft.log_attempt(PH, tk, y, q, "status decision (opening screen)", o.get("source_url", ""), "", "partial_only",
                   o.get("file", ""), why)

new = not BLOCK.exists()
blocked = set() if new else {r["url"] for r in csv.DictReader(open(BLOCK, encoding="utf-8"))}
for (tk, y, q), why in LLM.items():
    o = row(tk, y, q)
    f, url = o.get("file", ""), o.get("source_url", "")
    if o.get("outcome") == "new_complete" and f:
        prev = next((h["previous_outcome"] for h in reversed(o.get("history", [])) if h.get("phase") == "recovery-3"),
                    None) or o.get("reconciliation", {}).get("previous_outcome") or "unavailable_online"
        src, dst = ROOT / f, FC / "quarantine" / Path(f).name
        if src.exists() and not dst.exists():
            shutil.move(str(src), str(dst))
        if f not in {r["file"] for r in csv.DictReader(open(EXC, encoding="utf-8"))}:
            with open(EXC, "a", newline="", encoding="utf-8") as fh:
                csv.writer(fh, lineterminator="\n").writerow([f, f"LLM-processed text: {why}", "quarantined (recovery-4 screen)"])
        ft.update_result(tk, y, q, f"LLM-processed text: {why}; file quarantined, status restored", PH, outcome=prev,
                         transcript_quality="none", file="", quarantined_file=f"sp493/full_coverage/quarantine/{Path(f).name}",
                         add_searches=[f"{url}: rejected 2026-11-05, {why}"])
        ft.log_attempt(PH, tk, y, q, "quarantine LLM-processed file", url, 200, prev, f, why)
    if url and url not in blocked:
        with open(BLOCK, "a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            if new:
                w.writerow(["url", "ticker", "calendar_year", "calendar_quarter", "reason"])
                new = False
            w.writerow([url, tk, y, q, why])
        blocked.add(url)
print("done")
