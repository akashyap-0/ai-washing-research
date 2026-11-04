"""Phase 0b: first-public-date evidence from SEC EDGAR submissions (one request per firm, <10 req/s).
Writes sp493/full_coverage/first_public_evidence.csv. Raw JSON is cached under cache/sp493_sources/sec/.
Rule: if the submissions index has older-history files, the firm filed before the 'recent' window, so it was
public long before 2021 ("before 2021" only if the oldest filing we can see is before 2021-01-01 or older files exist).
Otherwise the earliest filing date, and the first 424B4/S-1 prospectus date, bound the listing date.
"""
import csv
import json
import os
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent.parent
CACHE = ROOT / "cache" / "sp493_sources" / "sec"
CACHE.mkdir(parents=True, exist_ok=True)
UA = os.environ.get("SEC_USER_AGENT", "")   # "Name project email": set in the environment, not in the repo
if not UA:
    raise SystemExit("set SEC_USER_AGENT to 'Name project email' first (SEC requires a contact)")

rows = []
for u in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8")):
    p = CACHE / f"CIK{u['cik']}.json"
    if not p.exists():
        time.sleep(0.25)
        r = requests.get(f"https://data.sec.gov/submissions/CIK{u['cik']}.json", headers={"User-Agent": UA}, timeout=60)
        if r.status_code != 200:
            rows.append({"ticker": u["ticker"], "cik": u["cik"], "first_public_date": "unknown",
                         "evidence": f"SEC submissions HTTP {r.status_code}"})
            continue
        p.write_bytes(r.content)
    j = json.loads(p.read_bytes())
    f = j["filings"]["recent"]
    dates = list(f["filingDate"])
    older = j["filings"].get("files", [])
    first = min(dates)
    pros = sorted(d for d, form in zip(dates, f["form"]) if form in ("424B4", "424B1", "S-1", "S-1/A", "10-12B", "8-A12B", "424B3"))
    if older or first < "2021-01-01":
        fp, ev = "before 2021", f"SEC submissions: filings predate 2021 (earliest visible {first}; {len(older)} older history files)"
    else:
        fp = pros[0] if pros else first
        ev = (f"SEC submissions complete history starts {first}; first listing/prospectus form {pros[0] if pros else 'none'}"
              f" (name at SEC: {j.get('name')}; former names: {[n['name'] for n in j.get('formerNames', [])][:2]})")
    rows.append({"ticker": u["ticker"], "cik": u["cik"], "first_public_date": fp, "evidence": ev})

out = ROOT / "sp493/full_coverage/first_public_evidence.csv"
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
late = [r for r in rows if r["first_public_date"] not in ("before 2021", "unknown")]
print(len(rows), "firms;", len(late), "first public on/after 2021-01-01;", sum(r["first_public_date"] == "unknown" for r in rows), "unknown")
for r in late:
    print(r["ticker"], r["first_public_date"])
