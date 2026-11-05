"""Check that every new_complete row in results/*.json points at a file that exists and is not quarantined, and that
every firm in the universe has a results log.
Usage: python sp493/full_coverage/verify_claims.py"""
import csv
import glob
import json
import os

miss, quar, n = [], [], 0
for p in sorted(glob.glob("sp493/full_coverage/results/*.json")):
    for o in json.load(open(p, encoding="utf-8")):
        if o.get("outcome") == "new_complete":
            n += 1
            f = (o.get("file") or "").replace(os.sep, "/").replace("\\", "/")
            if not f or not os.path.exists(f):
                miss.append((os.path.basename(p), o.get("calendar_year"), o.get("calendar_quarter"), f))
            elif "/quarantine/" in f:
                quar.append((os.path.basename(p), o.get("calendar_year"), o.get("calendar_quarter"), f))
print(n, "new_complete rows;", len(miss), "with a missing file;", len(quar), "pointing into quarantine")
for m in miss + quar:
    print("  ", m)
logs = {os.path.basename(p)[:-5] for p in glob.glob("sp493/full_coverage/results/*.json")}
universe = [r["ticker"] for r in csv.DictReader(open("sp493/universe.csv", encoding="utf-8"))]
print(len(logs), "results logs for", len(universe), "firms; firms without a log:", [t for t in universe if t not in logs])
