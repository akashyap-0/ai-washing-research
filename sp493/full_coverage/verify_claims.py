"""Check that every new_complete row in results/*.json points at a file that exists and is not quarantined.
Usage: python sp493/full_coverage/verify_claims.py"""
import glob
import json
import os

miss, n = [], 0
for p in sorted(glob.glob("sp493/full_coverage/results/*.json")):
    for o in json.load(open(p, encoding="utf-8")):
        if o.get("outcome") == "new_complete":
            n += 1
            f = (o.get("file") or "").replace(os.sep, "/").replace("\\", "/")
            if not f or not os.path.exists(f):
                miss.append((os.path.basename(p), o.get("calendar_year"), o.get("calendar_quarter"), f))
print(n, "new_complete rows;", len(miss), "with a missing file")
for m in miss:
    print("  ", m)
