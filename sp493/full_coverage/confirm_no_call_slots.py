"""Confirmations made 2026-11-05 (each slot checked with a web search; evidence logged).

KVUE 2025 Q3  Kenvue cancelled the call (merger with Kimberly-Clark announced the same day) and posted prepared
              remarks instead (8-K exhibit q325earningsscript.htm; IR PDF already on disk). Same rule as Loews
              (researcher decision 2026-11-05): company-published remarks count as the call text when no live call
              was held -> new_complete, official_verbatim, labelled PREPARED REMARKS ONLY.
KVUE 2025 Q4, 2026 Q1, 2026 Q2  no call and no remarks: handled as not_applicable in build_final_ledger.py
              (NO_CALL_SLOTS); logged here.
WMB 2021 Q4, 2022 Q4, 2025 Q4  NOT 'no call': Williams presents Q4 results at its Analyst Day webcast (management
              presentations plus analyst Q&A; MarketBeat carries the 2023 one as 'Q4 2023 & Analyst Day'). No open
              transcript was found for these three -> unavailable_online, next step a transcript database.
Every change is logged in recovery_log.csv and kept in the results-row history. Idempotent.
Usage: python sp493/full_coverage/confirm_no_call_slots.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402

PH = "recovery-4-decisions"
TODAY = "2026-11-05"


def row(tk, y, q):
    rows = json.loads((ft.RESULTS / f"{tk}.json").read_text(encoding="utf-8"))
    return next((o for o in rows if o.get("calendar_year") == y and str(o.get("calendar_quarter")).lstrip("Q") == str(q)), {})


# KVUE 2025 Q3: prepared remarks count (no live call)
f = "sp493/full_coverage/raw/official_text/kvue/KVUE_2025_Q3_prepared_remarks_official_text.md"
note = ("PREPARED REMARKS ONLY: Kenvue held no live earnings call this quarter (cancelled when the Kimberly-Clark merger "
        "was announced); the company-published prepared remarks are used as the call text (researcher decision "
        f"{TODAY}); no Q&A exists")
o = row("KVUE", 2025, 3)
if o.get("outcome") != "new_complete":
    url = o.get("source_url", "")
    ft.update_result("KVUE", 2025, 3, note, PH, outcome="new_complete", transcript_quality="official_verbatim", file=f,
                     text_scope="prepared_remarks_only",
                     add_searches=[f"WebSearch {TODAY} 'Kenvue third quarter 2025 results conference call cancelled': "
                                   "release says Kenvue will no longer host the planned call; prepared remarks posted "
                                   "(SEC 8-K exhibit q325earningsscript.htm)"])
    ft.log_attempt(PH, "KVUE", 2025, 3, "status decision (no live call; count prepared remarks)", url, "", "new_complete", f, note)

for y, q in ((2025, 4), (2026, 1), (2026, 2)):
    ft.log_attempt(PH, "KVUE", y, q, "confirm no call held", "https://www.businesswire.com/news/home/20260204640806/en/"
                   if (y, q) == (2025, 4) else "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001944048",
                   "", "not_applicable", "",
                   f"WebSearch {TODAY}: results announcement states Kenvue will not host a quarterly conference call "
                   "(pending Kimberly-Clark transaction); 8-K exhibits are the press release only, no remarks script")

WMB = {(2021, 4): ("2022-02-22", "https://www.businesswire.com/news/home/20220221005363/en"),
       (2022, 4): ("2023-02-21", "https://www.businesswire.com/news/home/20230130005060/en"),
       (2025, 4): ("2026-02-10", "https://investor.williams.com/news-releases/news-release-details/"
                                 "williams-delivers-another-year-record-results-company-host-0")}
for (y, q), (day, url) in WMB.items():
    o = row("WMB", y, q)
    if o.get("outcome") != "requires_review":
        continue
    why = (f"confirmed {TODAY}: Williams presented Q4 results at its Analyst Day webcast on {day} (management "
           "presentations plus analyst Q&A), so a call was held; no open transcript of it was found (ROIC, "
           "stockanalysis, MarketBeat pages carry none); next step a transcript database")
    ft.update_result("WMB", y, q, why, PH, outcome="unavailable_online", transcript_quality="none",
                     add_searches=[f"WebSearch {TODAY} 'Williams fourth quarter {y} results ... Analyst Day': {url}"])
    ft.log_attempt(PH, "WMB", y, q, "status decision (call held at Analyst Day; no open transcript)", url, "",
                   "unavailable_online", "", why)
print("done")
