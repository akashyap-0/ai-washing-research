"""Integrity check of agent-written raw transcripts: wrong-company text, empty/short bodies, duplicate bodies,
credential leaks, outcome tally. Every flag is matched against the recorded decision in integrity_dispositions.csv
(written by build_final_ledger.py); flags with no decision are listed as unreviewed.
Read-only. Usage: python sp493/full_coverage/integrity_check.py"""
import collections
import csv
import glob
import hashlib
import json
import os
import re

DISPOSITIONS = "sp493/full_coverage/integrity_dispositions.csv"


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
BY_FOLDER = {r["folder"]: t for t, r in U.items()}       # e.g. folder bf-b -> ticker BF.B
ALIASES = {"COR": {"amerisource", "amerisourcebergen", "cencora"}, "CPAY": {"fleetcor", "corpay"}, "DPZ": {"domino"},
           "DHI": {"horton"}, "GEN": {"nortonlifelock", "symantec"}, "P": {"pure storage"}, "CMCSA": {"comcast"},
           "BNY": {"mellon", "bny"}, "MRSH": {"marsh", "mclennan"}, "META": {"facebook"},
           "SMCI": {"super micro"}, "SKYD": {"paramount"},
           "RVTY": {"perkinelmer"}, "XYZ": {"square"}, "EXE": {"chesapeake"}, "COHR": {"ii-vi"}}   # names companies use for themselves


OPEN_RX = re.compile(r"welcome|good (morning|afternoon|day|evening)|standing by|conference call|earnings call|ladies and "
                     r"gentlemen|listen-only|thank you for (joining|attending)|thanks for joining|thank you all for joining|webinar|my name is|investor relations|"
                     r"forward-looking|joining (us|me)|with me (today|on)|dialing in|safe harbor", re.I)
QA_START_RX = re.compile(r"(will now begin|we'll now begin|now open|begin) the question|^.{0,300}first question", re.I | re.S)
LLM_RX = re.compile(r"Identify speakers: begin each|\{thought|Every paragraph must begin with a speaker label|"
                    r"Never output an unlabeled paragraph|Do not paraphrase, summarize, shorten")


def check(files=None):
    """Return (suspects, duplicate-body groups, files with credential hits) for the raw transcript files."""
    files = files or sorted(f.replace(os.sep, "/") for f in glob.glob("sp493/full_coverage/raw/*/*/*.md"))
    bad, hashes, secret = [], collections.defaultdict(list), []
    for f in files:
        t = open(f, encoding="utf-8", errors="replace").read()
        tk = BY_FOLDER.get(f.split("/")[4], f.split("/")[4].upper())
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
        if LLM_RX.search(body):
            bad.append((f, "LLM instruction text in transcript (publisher post-processing; not verbatim)"))
        if "/secondary_verbatim/" in f and (not OPEN_RX.search(body[:1500]) or QA_START_RX.search(body[:600])):
            bad.append((f, "no call opening in first 1,500 characters (text may start mid-call or at Q&A)"))
        hashes[hashlib.sha256(body.encode()).hexdigest()].append(f)
        if any(x in t for x in SECRETS):
            secret.append(f)
    return bad, [v for v in hashes.values() if len(v) > 1], secret


def main():
    files = sorted(f.replace(os.sep, "/") for f in glob.glob("sp493/full_coverage/raw/*/*/*.md"))
    print("files", len(files), dict(collections.Counter(f.split("/")[3] for f in files)))
    bad, dups, secret = check(files)
    disp = {}
    if os.path.exists(DISPOSITIONS):
        disp = {r["file"]: r for r in csv.DictReader(open(DISPOSITIONS, encoding="utf-8"))}
    print("suspect", len(bad))
    for f, why in bad:
        d = disp.get(f)
        print("  ", (f, why), "->", f"{d['disposition']} ({d['ledger_effect']})" if d else "UNREVIEWED")
    print("unreviewed suspects", sum(f not in disp for f, _ in bad))
    print("duplicate bodies", dups)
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


if __name__ == "__main__":
    main()
