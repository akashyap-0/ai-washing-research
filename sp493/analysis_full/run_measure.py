"""B4 + B5: run the unchanged AI-sentence classifier over every complete S&P 493 transcript.

Reads   sp493/coverage/full_transcript_coverage.csv (the ledger) and each canonical transcript
        (the encoding-repaired copy where the ledger names one).
Writes  sp493/analysis_full/
          call_measures.csv     one row per complete company-quarter: unit and word counts, AI counts,
                                parser, section method (counts only; committed)
          missing_files.csv     complete ledger rows whose file is not on this machine (committed)
          sentences.csv.gz      every unit with its verdict and text: LOCAL ONLY (git-excluded),
                                because it holds third-party transcript text

How a transcript becomes classified units:
  - Layouts the filter already parses (Motley Fool, FactSet CallStreet, "[mm:ss]" machine
    transcripts) go through filter_earnings_calls.parse(), exactly as process_file runs them.
  - Every other layout (Refinitiv/LSEG StreetEvents and company-made official PDFs, MarketBeat,
    ROIC, stockanalysis.com, other secondary pages) goes through generic_turns() below: drop page
    furniture and running headers/footers, cut vendor disclaimers, drop speaker-label lines, then
    split prepared remarks from Q&A at an explicit Q&A header or, failing that, at the filter's
    own Q&A phrases (QA_MARKERS "fool" and "nvidia").
  - Every unit is classified by filter_earnings_calls.classify(), unchanged. The run stops if the
    filter file's SHA-256 differs from sp493/ENVIRONMENT.txt.
Word-based share (B5): words inside matches of the filter's CORE_TERMS (plus its machine-only
lower-case "ai" rule on machine transcripts) divided by all words.

Usage: python sp493/analysis_full/run_measure.py [--tickers A,B] [--limit N]
"""
import argparse
import collections
import csv
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import filter_earnings_calls as fec  # noqa: E402

OUT = ROOT / "sp493" / "analysis_full"
LEDGER = ROOT / "sp493" / "coverage" / "full_transcript_coverage.csv"
RESULTS = ROOT / "sp493" / "full_coverage" / "results"
CHATGPT = "2022-11-30"
COMPLETE = {"new_complete", "existing_complete"}
FEC_LAYOUTS = {"fool", "factset", "captions"}

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’&.-]*")
QA_HEADER = re.compile(r"^\s*(?:QUESTIONS?\s*(?:AND|&)\s*ANSWERS?(?:\s+SESSION)?|QUESTION[- ]AND[- ]ANSWER"
                       r"(?:\s+SESSION)?|Q\s*&\s*A(?:\s+SESSION)?)\s*:?\s*$", re.I)
PREP_HEADER = re.compile(r"^\s*(?:PRESENTATION|PREPARED (?:MANAGEMENT )?REMARKS|MANAGEMENT DISCUSSION SECTION)"
                         r"\s*:?\s*$", re.I)
DISCLAIMER = re.compile(r"^\s*DISCLAIMER\s*:?\s*$", re.I)
FURNITURE = re.compile(r"www\.(?:refinitiv|lseg|callstreet|factset)\.com|STREETEVENTS|1-877-FACTSET|^copyright\b|"
                       r"©|\ball rights reserved\b|^page \d+(?: of \d+)?$|^total pages\b|contact us$|^\d{1,3}$|"
                       r"^-\s*\d{1,3}\s*-$", re.I)
SENT_INSIDE = re.compile(r"[.?!]\s+[A-Z]")
TIMESTAMP = re.compile(r"\[\d{1,2}:\d{2}(?::\d{2})?\]")
QA_PHRASE = re.compile("|".join(f"(?:{fec.QA_MARKERS[k].pattern})" for k in ("fool", "nvidia")), re.I)


def check_filter_hash():
    env = (ROOT / "sp493" / "ENVIRONMENT.txt").read_text(encoding="utf-8")
    want = re.search(r"filter_earnings_calls\.py sha256: ([0-9a-f]{64})", env).group(1)
    got = hashlib.sha256((ROOT / "filter_earnings_calls.py").read_bytes()).hexdigest()
    if got != want:
        sys.exit(f"filter_earnings_calls.py has changed (sha256 {got[:12]} != {want[:12]}); stopping")


def read_text(path):
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace"), "cp1252"


def source_tier(row):
    q = row["transcript_quality"]
    if q == "official_verbatim":
        return "official"
    if q == "official_machine_transcript":
        return "machine"
    pub = (row["source_publisher"] + " " + row["source_url"] + " " + row["canonical_file"]).lower()
    if "fool" in pub or "/earnings_calls/" in pub:
        return "fool"
    return "secondary"          # MarketBeat, ROIC, stockanalysis (mostly Quartr-derived) and other open sites


def secondary_site(row):
    pub = (row["source_publisher"] + " " + row["source_url"]).lower()
    for site in ("marketbeat", "roic", "stockanalysis"):
        if site in pub:
            return site
    return "other" if source_tier(row) == "secondary" else ""


def prepared_only_files():
    """Files counted as the call although they are prepared remarks only (Loews, Kenvue: researcher decision)."""
    files = set()
    for p in RESULTS.glob("*.json"):
        for o in json.loads(p.read_text(encoding="utf-8")):
            if o.get("text_scope") == "prepared_remarks_only" and o.get("file"):
                files.add(o["file"].replace("\\", "/"))
    return files


def is_label(line, block_has_more):
    """A speaker-label line: short, title-like, no sentence punctuation (e.g. 'Hans Vestberg Verizon
    Communications Inc. - Chairman & CEO', 'Operator', 'Jane Doe, CFO [00:01:23]')."""
    s = line.strip()
    if s in ("Operator", "Operator:"):
        return True
    words = s.split()
    if not words or len(words) > 12 or fec.TERMINAL.search(s) or SENT_INSIDE.search(s):
        return False
    if TIMESTAMP.search(s) or s.endswith(":"):
        return True
    caps = sum(w[:1].isupper() or not w[:1].isalpha() for w in words) / len(words)
    return block_has_more and caps >= 0.6


def generic_turns(body):
    """Body text -> (turns, section_method, flags) for layouts the filter has no parser for."""
    lines = body.replace("\f", "\n").splitlines()
    cut = next((i for i, l in enumerate(lines) if DISCLAIMER.match(l)), None)
    if cut is not None and cut > len(lines) * 0.5:
        lines = lines[:cut]
    counts = collections.Counter(l.strip() for l in lines if l.strip())
    clean = []
    for l in lines:
        s = l.strip()
        if s and (FURNITURE.search(s) or (counts[s] >= 3 and len(s.split()) <= 15 and not fec.TERMINAL.search(s))):
            continue                                   # page furniture, running headers/footers, repeated labels
        clean.append(s)
    start = next((i for i, l in enumerate(clean) if PREP_HEADER.match(l)), None)
    if start is not None:
        clean = clean[start + 1:]                      # drop cover page and participant lists
    qa_at = next((i for i, l in enumerate(clean) if QA_HEADER.match(l)), None)
    blocks, cur = [], []
    for i, l in enumerate(clean):
        if not l or i == qa_at or PREP_HEADER.match(l):
            if cur:
                blocks.append((cur, i))
            cur = []
            continue
        cur.append(l)
    if cur:
        blocks.append((cur, len(clean)))
    turns = []
    for blk, end in blocks:
        while blk and is_label(blk[0], len(blk) > 1):
            blk = blk[1:]
        if not blk:
            continue
        section = fec.QA if qa_at is not None and end > qa_at else fec.PREPARED
        turns.append(fec.Turn(section, fec.UNLABELED, fec.join_lines(blk), "punkt"))
    flags = []
    if qa_at is not None:
        method = "explicit Q&A header"
    else:
        turns, found = fec.split_qa(turns, QA_PHRASE)
        method = "Q&A phrase (filter markers)" if found else "none"
        if not found:
            flags.append("Q&A start not detected: all text under Prepared remarks")
    return turns, method, flags


def ai_word_count(sentence, machine):
    scrubbed = fec.SURNAME_AI.sub(" ", sentence)
    spans = [m.span() for _, rx in fec.CORE_TERMS for m in rx.finditer(scrubbed)]
    if machine:
        spans += [m.span() for m in fec.MACHINE_AI.finditer(scrubbed)]
    if not spans:
        return 0
    covered = set()
    for a, b in spans:
        covered.update(range(a, b))
    return sum(1 for m in WORD.finditer(scrubbed) if any(i in covered for i in range(m.start(), m.end())))


def measure(path, folder, force_generic=False):
    """Returns (call-level dict, list of unit dicts)."""
    text, enc = read_text(path)
    meta, body = fec.split_metadata(text)
    try:
        fmt = fec.detect_format(folder, meta, body)
    except ValueError:
        fmt = None
    crashed = "filter parser produced zero units" if force_generic else None
    if force_generic:
        fmt = None
    if fmt in FEC_LAYOUTS:
        try:
            turns, _, flags, fmt = fec.parse(folder, meta, body)
        except Exception as e:                         # a bug inside the filter's own parser (it is not edited)
            crashed, fmt = f"{fmt} parser raised {type(e).__name__}", None
    if fmt in FEC_LAYOUTS:
        parser, method = f"filter:{fmt}", ("filter parser" if fmt != "captions" else "filter caption markers")
        if fmt == "captions" and not any(t.section == fec.QA for t in turns):
            turns, found = fec.split_qa(turns, QA_PHRASE)       # the filter's caption markers are Mag 7-specific
            method = "Q&A phrase (filter markers)" if found else "none"
    else:
        turns, method, flags = generic_turns("\n".join(body))
        parser = "generic" if not crashed else "generic (fallback)"
        if crashed:
            flags = [crashed + "; read with the generic reader"] + flags
    machine = fmt in fec.MACHINE_FORMATS
    units = []
    for ti, turn in enumerate(turns):
        t = turn.text if turn.unit_mode == "lines" else fec.join_lines(turn.text.split("\n"))
        for sent in fec.split_sentences(t, turn.unit_mode):
            v = fec.classify(sent, machine=machine, company=folder)
            units.append({"section": "qa" if turn.section == fec.QA else "prepared", "turn": ti,
                          "kind": v.kind, "uncertain": int("uncertain" in v.flags), "terms": ";".join(v.terms),
                          "words": len(WORD.findall(sent)), "ai_words": ai_word_count(sent, machine), "text": sent})
    c = collections.Counter()
    for u in units:
        sec = u["section"]
        c["units"] += 1
        c[f"units_{sec}"] += 1
        c["words"] += u["words"]
        c["ai_words"] += u["ai_words"]
        if u["kind"] == "ai":
            c["ai"] += 1
            c[f"ai_{sec}"] += 1
            c["ai_weak_only" if u["uncertain"] else "ai_core"] += 1
        elif u["kind"] in ("auto", "infra"):
            c[f"borderline_{u['kind']}"] += 1
    if not units and parser.startswith("filter") and not force_generic:
        return measure(path, folder, force_generic=True)
    if not units:
        flags = flags + ["PARSE FAILED: zero units"]
    return {"parser": parser, "section_method": method, "encoding": enc, "parse_flags": "; ".join(flags),
            **{k: c[k] for k in ("units", "units_prepared", "units_qa", "ai", "ai_prepared", "ai_qa", "ai_core",
                                 "ai_weak_only", "borderline_auto", "borderline_infra", "words", "ai_words")}}, units


CALL_FIELDS = ["ticker", "security", "calendar_year", "calendar_quarter", "fiscal_period_label", "call_date",
               "post_chatgpt", "source_tier", "secondary_site", "source_publisher", "prepared_remarks_only",
               "file_read", "parser", "section_method", "encoding", "units", "units_prepared", "units_qa", "ai",
               "ai_prepared", "ai_qa", "ai_core", "ai_weak_only", "borderline_auto", "borderline_infra", "words",
               "ai_words", "ai_share", "ai_core_share", "ai_word_share", "parse_flags"]
UNIT_FIELDS = ["unit_id", "ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "source_tier", "section",
               "turn", "idx", "kind", "uncertain", "terms", "words", "ai_words", "text"]


def post_chatgpt(row):
    d = row["call_date"]
    if re.match(r"\d{4}-\d\d-\d\d$", d or ""):
        return int(d >= CHATGPT)
    return int((int(row["calendar_year"]), int(row["calendar_quarter"])) >= (2022, 4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers")
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()
    check_filter_hash()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [r for r in csv.DictReader(open(LEDGER, encoding="utf-8"))
            if r["eligibility_status"] == "eligible" and r["coverage_status"] in COMPLETE]
    if args.tickers:
        keep = set(args.tickers.upper().split(","))
        rows = [r for r in rows if r["ticker"] in keep]
    if args.limit:
        rows = rows[:args.limit]
    prepared_only = prepared_only_files()
    calls, missing = [], []
    with gzip.open(OUT / "sentences.csv.gz", "wt", encoding="utf-8", newline="") as gz:
        uw = csv.DictWriter(gz, fieldnames=UNIT_FIELDS)
        uw.writeheader()
        for n, r in enumerate(rows, 1):
            canon = r["canonical_file"].replace("\\", "/")
            use = (r.get("encoding_repaired_file") or "").replace("\\", "/") or canon
            if not (ROOT / use).exists() and (ROOT / canon).exists():
                use = canon                            # repaired copies are local-only; read the original instead
            path = ROOT / use
            if not path.exists():
                missing.append({"ticker": r["ticker"], "calendar_year": r["calendar_year"],
                                "calendar_quarter": r["calendar_quarter"], "source_tier": source_tier(r),
                                "file": use})
                continue
            folder = Path(canon).parent.name
            m, units = measure(path, folder)
            post = post_chatgpt(r)
            tier = source_tier(r)
            call = {"ticker": r["ticker"], "security": r["security"], "calendar_year": r["calendar_year"],
                    "calendar_quarter": r["calendar_quarter"], "fiscal_period_label": r["fiscal_period_label"],
                    "call_date": r["call_date"], "post_chatgpt": post, "source_tier": tier,
                    "secondary_site": secondary_site(r), "source_publisher": r["source_publisher"],
                    "prepared_remarks_only": int(canon in prepared_only), "file_read": use, **m}
            call["ai_share"] = round(m["ai"] / m["units"], 6) if m["units"] else ""
            call["ai_core_share"] = round(m["ai_core"] / m["units"], 6) if m["units"] else ""
            call["ai_word_share"] = round(m["ai_words"] / m["words"], 6) if m["words"] else ""
            calls.append(call)
            uid = f"{r['ticker']}_{r['calendar_year']}Q{r['calendar_quarter']}"
            for i, u in enumerate(units):
                uw.writerow({"unit_id": f"{uid}_{i}", "ticker": r["ticker"], "calendar_year": r["calendar_year"],
                             "calendar_quarter": r["calendar_quarter"], "post_chatgpt": post, "source_tier": tier,
                             "idx": i, **u})
            if n % 500 == 0:
                print(f"  {n}/{len(rows)}", flush=True)
    with open(OUT / "call_measures.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CALL_FIELDS)
        w.writeheader()
        w.writerows(calls)
    with open(OUT / "missing_files.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ticker", "calendar_year", "calendar_quarter", "source_tier", "file"])
        w.writeheader()
        w.writerows(missing)
    tiers = collections.Counter(c["source_tier"] for c in calls)
    print(f"measured {len(calls)} calls {dict(tiers)}; {len(missing)} files not on this machine "
          f"{dict(collections.Counter(m['source_tier'] for m in missing))}")
    print("parsers:", dict(collections.Counter(c["parser"] for c in calls)))
    print("section methods:", dict(collections.Counter(c["section_method"] for c in calls)))


if __name__ == "__main__":
    main()
