"""Researcher decision (Advik, 2026-11-05): Loews prepared remarks count as the quarter's call text.

From 2022 Q4 on, Loews Corporation (L) held no live earnings call. Each quarter it published written prepared
remarks (CEO / CFO), as an SEC 8-K exhibit 99.2 through 2023 and as a PDF on its IR site afterwards. Those
company-published remarks are already on disk under raw/official_text/l/ (wording unmodified). Per the decision they
become the canonical text for the 15 slots, tier official_verbatim, and every row says plainly that the text is
prepared remarks only (no live call, no Q&A), so analyses can include or exclude them.
The files are not edited (their headers still say PARTIAL from the original collection; the ledger note explains).
Every change is logged in recovery_log.csv and kept in the results-row history. Idempotent.
Usage: python sp493/full_coverage/loews_prepared_remarks.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402

PH = "recovery-4-decisions"
NOTE = ("PREPARED REMARKS ONLY: Loews held no live earnings call this quarter; the company-published written CEO/CFO "
        "remarks are used as the call text (researcher decision 2026-11-05); no Q&A exists")
SLOTS = [(2022, 4)] + [(y, q) for y in (2023, 2024, 2025) for q in (1, 2, 3, 4)] + [(2026, 1), (2026, 2)]

for y, q in SLOTS:
    f = f"sp493/full_coverage/raw/official_text/l/L_{y}_Q{q}_official_text.md"
    head = (ft.ROOT / f).read_text(encoding="utf-8").partition("\n---\n")[0]
    url = next((ln.split(":", 1)[1].strip() for ln in head.splitlines() if ln.lstrip("- ").startswith("Source URL")), "")
    rows = json.loads((ft.RESULTS / "L.json").read_text(encoding="utf-8"))
    o = next(o for o in rows if o.get("calendar_year") == y and str(o.get("calendar_quarter")).lstrip("Q") == str(q))
    if o.get("outcome") == "new_complete" and o.get("file") == f:
        continue
    ft.update_result("L", y, q, NOTE, PH, outcome="new_complete", transcript_quality="official_verbatim", file=f,
                     source_url=url, source_publisher="Loews Corporation (company-published prepared remarks)",
                     text_scope="prepared_remarks_only")
    ft.log_attempt(PH, "L", y, q, "status decision (researcher: count prepared remarks)", url, "", "new_complete", f, NOTE)
print("done")
