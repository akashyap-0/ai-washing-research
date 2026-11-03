"""Print the working brief for one firm: universe row, fiscal year end, and every calendar-quarter slot
(2021 Q1 - 2026 Q2) with its current status. Used by the search agents. Read-only.
Usage: python sp493/full_coverage/firm_brief.py TICKER
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
t = sys.argv[1].upper()
u = next(r for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8")) if r["ticker"] == t)
MONTH = {"1": "Jan", "2": "Feb", "3": "Mar", "4": "Apr", "5": "May", "6": "Jun", "7": "Jul", "8": "Aug",
         "9": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"}
print(f"{u['security']} ({u['ticker']}; other tickers: {u['other_tickers'] or 'none'})  CIK {u['cik']}")
print(f"sector {u['gics_sector']} / {u['gics_sub_industry']};  added to S&P 500: {u['date_added']}")
print(f"fiscal year end (SEC): month {u['fye_month']} ({MONTH[u['fye_month']]});  folder name: {u['folder']}\n")
print("calendar quarter | status | fiscal label | call date | existing file / URL")
for r in csv.DictReader(open(ROOT / "sp493/full_coverage/panel_work.csv", encoding="utf-8")):
    if r["ticker"] != t:
        continue
    note = {"existing_complete": "HAVE (Fool verbatim; keep)", "tierB_fallback": "FALLBACK ONLY (Fool LLM page; needs real transcript)",
            "todo": "NEED"}[r["work_status"]]
    print(f"{r['calendar_year']} Q{r['calendar_quarter']} | {note} | {r['fiscal_period_label'] or '-'} | "
          f"{r['call_date'] or '-'} | {r['canonical_file'] or r['secondary_source_url'] or '-'}")
