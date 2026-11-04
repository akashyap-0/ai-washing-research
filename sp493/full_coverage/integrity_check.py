"""Integrity check of agent-written raw transcripts: wrong-company text, empty/short bodies, duplicate bodies,
credential leaks, outcome tally. Read-only. Usage: python sp493/full_coverage/integrity_check.py"""
import collections
import csv
import glob
import hashlib
import json
import os
import re

def _secrets():
    """Strings that must never appear in a saved file: read at run time from the gitignored login file."""
    out = []
    try:
        for line in open("cache/sp493_sources/.site_login", encoding="utf-8"):
            if "=" in line and not line.startswith("#"):
                out.append(line.split("=", 1)[1].strip())
    except OSError:
        pass
    return [x for x in out if x]


SECRETS = _secrets()
U = {r["ticker"]: r for r in csv.DictReader(open("sp493/universe.csv", encoding="utf-8"))}
ALIASES = {"COR": {"amerisource", "cencora"}, "CPAY": {"fleetcor", "corpay"}, "DPZ": {"domino"}, "DHI": {"horton"},
           "GEN": {"nortonlifelock", "symantec"}, "P": {"pure storage"}, "CMCSA": {"comcast"}, "BNY": {"mellon", "bny"}, "MRSH": {"marsh", "mclennan"}, "META": {"facebook"}}   # names companies use for themselves
files = [f.replace(os.sep, "/") for f in glob.glob("sp493/full_coverage/raw/*/*/*.md")]
print("files", len(files), dict(collections.Counter(f.split("/")[3] for f in files)))
bad, hashes, secret = [], collections.defaultdict(list), []
for f in files:
    t = open(f, encoding="utf-8", errors="replace").read()
    tk = f.split("/")[4].upper()
    _, _, body = t.partition("\n---\n")
    if not body.strip():
        bad.append((f, "no body"))
        continue
    sec = U[tk]["security"]
    names = {re.sub(r"[^a-z0-9.]", "", re.split(r"[ ,]", sec)[0].lower()), tk.lower().replace("-", ".")}
    names |= {w.lower() for w in re.findall(r"[A-Z]{2,}", sec)}          # e.g. BD for Becton Dickinson
    names |= {"bd"} if tk == "BDX" else set()
    names |= {"applovin", "apple loving"} if tk == "APP" else set()
    names |= {w for w in re.findall(r"[a-z]{4,}", sec.lower()) if w not in ("inc", "corp", "company", "group", "holdings", "international")}
    names |= ALIASES.get(tk, set())
    head = re.sub(r"[^a-z0-9. ]", " ", body[:6000].lower())
    if not any(re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", head) for n in names):
        bad.append((f, "company name absent from first 6,000 characters"))
    if len(body.split()) < 1500:
        bad.append((f, f"short {len(body.split())} words"))
    hashes[hashlib.sha256(body.encode()).hexdigest()].append(f)
    if any(x in t for x in SECRETS):
        secret.append(f)
print("suspect", len(bad))
for b in bad:
    print("  ", b)
print("duplicate bodies", [v for v in hashes.values() if len(v) > 1])
print("credential hits in raw files", secret)
oc = collections.Counter()
for p in glob.glob("sp493/full_coverage/results/*.json"):
    txt = open(p, encoding="utf-8").read()
    if any(x in txt for x in SECRETS):
        print("credential in", p)
    for o in json.loads(txt):
        if "outcome" in o:
            oc[(o["outcome"], o.get("transcript_quality"))] += 1
for k, v in sorted(oc.items(), key=lambda kv: -kv[1]):
    print(v, k)
