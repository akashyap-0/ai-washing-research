"""Phase 0/1: expected company-quarter panel (2021 Q1 - 2026 Q2) joined to existing Fool coverage.

Reads   sp493/universe.csv, sp493/coverage/half{1,2}_availability.csv
Writes  sp493/full_coverage/panel_work.csv   (working ledger; the final ledger is built in phase 5)
No network. Existing raw files are only referenced, never touched.
Existing Fool coverage only spans 2021 Q4 - 2026 Q2, so 2021 Q1-Q3 slots start as todo.
"""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SP = ROOT / "sp493"
QUARTERS = [(y, q) for y in range(2021, 2027) for q in range(1, 5) if (y, q) <= (2026, 2)]

FIELDS = ["ticker", "security", "cik", "assigned_half", "calendar_year", "calendar_quarter",
          "fiscal_period_label", "call_date", "eligibility_status", "work_status", "transcript_quality",
          "canonical_file", "source_publisher", "source_url", "secondary_source_url", "search_evidence", "notes"]


def rd(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


universe = rd(SP / "universe.csv")
avail = {}
for half in (1, 2):
    for r in rd(SP / "coverage" / f"half{half}_availability.csv"):
        avail[(r["ticker"], int(r["calendar_year"]), int(r["calendar_quarter"]))] = r
calls = {}
for half in (1, 2):
    for r in rd(SP / "coverage" / f"half{half}_calls.csv"):
        if r["status"] == "ok":
            calls[(r["ticker"], int(r["calendar_year"]), int(r["calendar_quarter"]))] = r

rows = []
for u in universe:
    for y, q in QUARTERS:
        a = avail.get((u["ticker"], y, q))
        row = {"ticker": u["ticker"], "security": u["security"], "cik": u["cik"],
               "assigned_half": u["assigned_half"], "calendar_year": y, "calendar_quarter": q,
               "fiscal_period_label": "", "call_date": "", "eligibility_status": "eligible",
               "work_status": "todo", "transcript_quality": "none", "canonical_file": "",
               "source_publisher": "", "source_url": "", "secondary_source_url": "", "search_evidence": "",
               "notes": ""}
        if a is None:
            row["notes"] = "outside existing Fool window (2021 Q1-Q3): not yet searched"
        elif a["status"] == "tierA":
            c = calls[(u["ticker"], y, q)]
            row.update(work_status="existing_complete", transcript_quality="secondary_verbatim",
                       fiscal_period_label=a["period_label"], call_date=a["call_date"],
                       canonical_file=c["file"].replace("\\", "/"), source_publisher="The Motley Fool (verbatim layout)",
                       source_url=a["url"], notes="Fool Tier A")
        elif a["status"] == "tierB":
            c = calls[(u["ticker"], y, q)]
            row.update(work_status="tierB_fallback", transcript_quality="llm_summary_only",
                       fiscal_period_label=a["period_label"], call_date=a["call_date"],
                       canonical_file=c["file"].replace("\\", "/"), secondary_source_url=a["url"],
                       notes="Fool Tier B (LLM layout): not complete; search for official/verbatim text")
        rows.append(row)

out = SP / "full_coverage" / "panel_work.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(len(rows), "slots =", len(universe), "firms x", len(QUARTERS), "quarters")
print(dict(Counter(r["work_status"] for r in rows)))
print("todo with no prior search (2021 Q1-Q3):", sum(r["notes"].startswith("outside") for r in rows))
print("todo inside Fool window (searched on Fool, no page):", sum(r["work_status"] == "todo" and not r["notes"].startswith("outside") for r in rows))
