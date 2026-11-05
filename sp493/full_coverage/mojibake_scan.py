"""Count files whose body contains UTF-8-read-as-cp1252 mojibake (e.g. 'Ä“', 'â€™'). Read-only.
Usage: python sp493/full_coverage/mojibake_scan.py"""
import collections
import glob
import os
import re

PAT = re.compile("(?:Ã.|Ä.|â€.|Â )")
by_tier, by_firm, rows = collections.Counter(), collections.Counter(), []
for f in glob.glob("sp493/full_coverage/raw/*/*/*.md"):
    f = f.replace(os.sep, "/")
    body = open(f, encoding="utf-8", errors="replace").read().partition("\n---\n")[2]
    n = len(PAT.findall(body))
    if n >= 3:
        by_tier[f.split("/")[3]] += 1
        by_firm[f.split("/")[4]] += 1
        rows.append((n, f))
print("files with mojibake (>=3 hits):", sum(by_tier.values()), dict(by_tier))
print("firms:", dict(by_firm.most_common(25)))
for n, f in sorted(rows, reverse=True)[:5]:
    print(n, f)
# Raw files are never rewritten, so the count above stays the same; the decision for each file is in the log.
LOG = "sp493/coverage/encoding_repair_log.csv"
if os.path.exists(LOG):
    import csv
    dec = {r["file"]: r["decision"] for r in csv.DictReader(open(LOG, encoding="utf-8"))}
    flagged = [f for _, f in rows]
    print("flagged files with a decision in", LOG, sum(f in dec for f in flagged), "of", len(flagged), "->",
          dict(collections.Counter(dec.get(f, "NO DECISION") for f in flagged)))
