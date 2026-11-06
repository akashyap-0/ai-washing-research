"""Status decisions from reading the source pages of slots the 2026-11-05 sweep rejected (cached pages only).

partial_only (the source text exists but is not a complete call; the source is recorded, nothing saved as complete):
  HSY 2026 Q1, Q2  ROIC text is Hershey's pre-recorded prepared-remarks discussion only; the analyst Q&A was a
                   separate live webcast that no open source transcribes
  ERIE 2021 Q1     ROIC text starts '[Call Starts Abruptly]' mid-introduction (1,657 words); Erie takes no questions
requires_review (a research-design decision, not a search problem):
  L (Loews)        for these quarters Loews held no live call: ROIC carries a CEO remarks transcript 'presubmitted by
                   Loews Corporation. No live call was conducted'. Whether a company-issued remarks script counts as
                   the quarter's call text is for the researchers to decide; not counted as complete meanwhile.
Every change is logged in recovery_log.csv and kept in the results-row history. Idempotent.
Usage: python sp493/full_coverage/fix_status_decisions.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402

PH = "recovery-4-decisions"
R = "https://www.roic.ai/quote/{}/transcripts/{}-year/{}-quarter"
DECISIONS = [
    ("HSY", 2026, 1, "partial_only", "partial", "ROIC text is the pre-recorded prepared-remarks discussion only "
     "(2,473 words); the analyst Q&A was a separate live webcast with no open transcript"),
    ("HSY", 2026, 2, "partial_only", "partial", "ROIC text is the pre-recorded prepared-remarks discussion only "
     "(2,112 words); the analyst Q&A was a separate live webcast with no open transcript"),
    ("ERIE", 2021, 1, "partial_only", "partial", "ROIC text begins '[Call Starts Abruptly]' mid-introduction "
     "(1,657 words); the opening of the recorded discussion is missing"),
] + [("L", y, q, "requires_review", "none", "Loews held no live call this quarter: ROIC carries CEO remarks "
      "'presubmitted by Loews Corporation. No live call was conducted'; whether a company-issued remarks script "
      "counts as the call text is a research-design decision") for y, q in
     ((2023, 1), (2023, 2), (2023, 3), (2023, 4), (2024, 1), (2024, 2), (2024, 3))]

for tk, y, q, outcome, quality, why in DECISIONS:
    rows = json.loads((ft.RESULTS / f"{tk}.json").read_text(encoding="utf-8"))
    o = next((o for o in rows if o.get("calendar_year") == y and str(o.get("calendar_quarter")).lstrip("Q") == str(q)), None)
    if o is None or o.get("outcome") in ("new_complete", outcome):
        continue
    url = R.format(tk, y, q)
    ft.update_result(tk, y, q, f"source page read 2026-11-05: {why}", PH, outcome=outcome, transcript_quality=quality,
                     add_searches=[f"2026-11-05 {url}: HTTP 200, {why}"])
    ft.log_attempt(PH, tk, y, q, "status decision (source page read)", url, 200, outcome, "", why)
print("done")
