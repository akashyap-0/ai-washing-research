"""Phase 5a: correct results/*.json records that disagree with the files on disk, and write the missing VRSN log.

Every correction keeps the earlier values under "reconciliation" (date, previous outcome/quality/file, reason),
so the agent's original claim stays visible. Idempotent: rerunning changes nothing once applied.
No network. Raw transcripts are only read, never written.
Usage: python sp493/full_coverage/reconcile_results.py
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
FC = ROOT / "sp493" / "full_coverage"
RES = FC / "results"
DATE = "2026-11-04"


def load(tk):
    return json.loads((RES / f"{tk}.json").read_text(encoding="utf-8"))


def save(tk, rows):
    (RES / f"{tk}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def slot(rows, y, q):
    for o in rows:
        if o.get("calendar_year") == y and str(o.get("calendar_quarter")).lstrip("Q") == str(q):
            return o
    raise KeyError((y, q))


def correct(tk, y, q, reason, **new):
    rows = load(tk)
    o = slot(rows, y, q)
    if "reconciliation" in o:
        return False
    o["reconciliation"] = {"date": DATE, "previous_outcome": o["outcome"], "previous_transcript_quality": o["transcript_quality"],
                           "previous_file": o.get("file", ""), "reason": reason}
    o.update(new)
    save(tk, rows)
    return True


def header(path):
    h = (ROOT / path).read_text(encoding="utf-8", errors="replace").partition("\n---\n")[0]
    get = lambda k: (re.search(rf"^[-* ]*{k}[^:\n]*:\**\s*(.*)$", h, re.M | re.I) or [None, ""])[1].strip()
    return {"call_date": get("Call date"), "fiscal": get("Fiscal period reported"), "publisher": get("Source publisher"),
            "url": get("Source URL"), "retrieved": get("Retrieval date"), "calq": get("Calendar quarter assigned")}


changes = []

# 1. BDX 2024 Q4 / FY25 Q1: the claimed file was quarantined (body is a Boston Scientific call) and never re-fetched.
changes.append(correct("BDX", 2024, 4,
    "claimed file was moved to sp493/full_coverage/quarantine/ (body is the Boston Scientific Q4 2024 call: cross-agent "
    "temp-file collision, see integrity_exceptions.csv); no BDX text on disk; re-fetch from source_url needed",
    outcome="requires_review", transcript_quality="none", file="",
    quarantined_file="sp493/full_coverage/quarantine/BDX_FY25_Q1_secondary_verbatim.md"))

# 2. AMGN: two header-only files and one 309-word fragment were logged as complete.
for y, q, why in [(2025, 1, "file has a header but an empty body"), (2025, 3, "file has a header but an empty body"),
                  (2026, 1, "body is a 309-word fragment (truncated extraction)")]:
    changes.append(correct("AMGN", y, q, why + "; re-fetch from source_url needed",
                           outcome="requires_review", transcript_quality="none"))

# 3. CPRT FY26 Q4: body contains an agent tool-call line referencing a local audio.mp3, so its provenance is unclear.
changes.append(correct("CPRT", 2026, 2,
    "body contains a stray agent tool-call line ('default_api:view_file ... audio.mp3') before the operator's first turn; "
    "it is unclear whether the text is the publisher's transcript or an agent transcription; left unedited",
    outcome="requires_review", transcript_quality="none"))

# 4. MCHP FY23 Q2: source begins mid-sentence in the CFO's remarks; how much of the prepared remarks is missing is unknown.
changes.append(correct("MCHP", 2022, 3,
    "source text begins mid-sentence in the CFO's prepared remarks (operator, safe harbor and opening remarks absent); "
    "extent of missing text unknown",
    outcome="requires_review", transcript_quality="none"))

# 5. AMCR: two complete MarketBeat transcripts were saved to disk after the slot was logged unavailable_online.
for y, q, name in [(2025, 2, "AMCR_FY25_Q4_secondary_verbatim.md"), (2025, 4, "AMCR_FY26_Q2_secondary_verbatim.md")]:
    f = f"sp493/full_coverage/raw/secondary_verbatim/amcr/{name}"
    h = header(f)
    changes.append(correct("AMCR", y, q,
        "a complete transcript for this call exists on disk (not referenced by the log); header and body checked: "
        "Amcor named, fiscal quarter stated in the operator/CFO remarks, prepared remarks and Q&A present",
        outcome="new_complete", transcript_quality="secondary_verbatim", file=f,
        source_publisher=h["publisher"], source_url=h["url"]))

# 6. VRSN: 16 raw files exist but the results log was never written (chunk 3 commit note). Rebuild it from the file headers.
if not (RES / "VRSN.json").exists():
    fp = {r["ticker"]: r for r in csv.DictReader(open(FC / "first_public_evidence.csv", encoding="utf-8"))}["VRSN"]
    rows = [{"first_public_date": fp["first_public_date"], "evidence": fp["evidence"],
             "note": f"Log rebuilt {DATE} from the 16 raw file headers; the searching agent's own search notes were not "
                     "saved, so 'searches' records only what the file headers show."}]
    for p in sorted((FC / "raw" / "secondary_verbatim" / "vrsn").glob("VRSN_*.md")):
        rel = p.relative_to(ROOT).as_posix()
        h = header(rel)
        y, q = (int(x) for x in re.match(r"(\d{4}) Q(\d)", h["calq"]).groups())
        rows.append({"calendar_year": y, "calendar_quarter": q, "fiscal_period_label": f"{y}_Q{q}", "call_date": h["call_date"],
                     "outcome": "new_complete", "transcript_quality": "secondary_verbatim", "file": rel,
                     "source_publisher": h["publisher"], "source_url": h["url"], "audio_url": "", "tos_note": "",
                     "searches": [f"reconstructed from file header (retrieved {h['retrieved']}): {h['url']}"],
                     "reconciliation": {"date": DATE, "previous_outcome": "", "previous_transcript_quality": "",
                                        "previous_file": "", "reason": "results log missing; rebuilt from raw file header"}})
    save("VRSN", rows)
    changes.append(True)

print("records changed this run:", sum(changes))
