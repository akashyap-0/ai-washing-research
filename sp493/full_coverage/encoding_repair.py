"""Phase 5b: encoding decisions for every raw transcript with mojibake or non-UTF-8 bytes. Raw files are never rewritten.

Two problems are handled:
  mojibake       UTF-8 text that was read as cp1252 and saved again as UTF-8 ('â€™' for a right quote, 'MondelÄ“z').
                 The cached MarketBeat pages for ALL 2024 Q2 and 2025 Q1 (cache/tmp_all/mbpages2/) contain the same
                 sequences, so at least there the fault is in the published page itself, not in our extraction.
  non_utf8       single cp1252/latin-1 bytes (0xA9 '©', 0xAD soft hyphen, 0xB7, 0xF3 'ó') in otherwise UTF-8 files,
                 from PDF text extraction of official transcripts.

Method (deterministic, logged per file):
  mojibake: each maximal sequence that is a well-formed UTF-8 byte sequence written in cp1252 characters
            (a lead char C2-F4 followed by the right number of continuation chars 80-BF) is decoded back to the one
            character it encodes. A file is 'repaired' only if afterwards no mojibake marker remains and the file's
            ASCII text is identical before and after (so no word changed). Otherwise the decision is requires_review:
            this happens where a byte was already lost as U+FFFD or is a byte cp1252 leaves undefined (0x81 0x8D 0x8F
            0x90 0x9D), so the original character cannot be known for certain.
  non_utf8: invalid bytes cannot be UTF-8, so each is decoded as cp1252; valid UTF-8 around them is kept.
The repaired copy goes to sp493/full_coverage/raw_encoding_repaired/<same path> (git-excluded like the secondary
texts); the raw file stays byte-identical and remains the canonical provenance copy.
Writes sp493/coverage/encoding_repair_log.csv. Usage: python sp493/full_coverage/encoding_repair.py
"""
import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
RAW = ROOT / "sp493" / "full_coverage" / "raw"
OUT = ROOT / "sp493" / "full_coverage" / "raw_encoding_repaired"
LOG = ROOT / "sp493" / "coverage" / "encoding_repair_log.csv"
MARK = re.compile("(?:Ã.|Ä.|â€.|Â )")          # same marker as mojibake_scan.py
SCAN_THRESHOLD = 3                               # mojibake_scan.py counts files with >= 3 markers

# Character each byte 0x80-0xFF shows as when UTF-8 is misread as cp1252. The five bytes cp1252 leaves undefined
# (0x81 0x8D 0x8F 0x90 0x9D) survive as the C1 control character of the same number, as browsers/decoders pass them.
UNDEF = (0x81, 0x8D, 0x8F, 0x90, 0x9D)
CP = {b: (chr(b) if b in UNDEF else bytes([b]).decode("cp1252")) for b in range(0x80, 0x100)}
BYTE = {c: b for b, c in CP.items()}
CONT = "".join(re.escape(CP[b]) for b in range(0x80, 0xC0))
LEAD2 = "".join(re.escape(CP[b]) for b in range(0xC2, 0xE0))
LEAD3 = "".join(re.escape(CP[b]) for b in range(0xE0, 0xF0))
LEAD4 = "".join(re.escape(CP[b]) for b in range(0xF0, 0xF5))
SEQ = re.compile(f"[{LEAD2}][{CONT}]|[{LEAD3}][{CONT}]{{2}}|[{LEAD4}][{CONT}]{{3}}")
# A marker left after repair counts only if it cannot be a real character: 'Ä'/'Ã' followed by an ASCII letter or
# digit is genuine text (e.g. 'GRÄFE'), since mojibake always pairs the lead with a byte 0x80-0xBF.
RESIDUAL = re.compile("(?:Ã|Ä)(?![A-Za-z0-9])|â€|Â ")


def fix_seq(m):
    s = m.group()
    try:
        return bytes(BYTE[c] for c in s).decode("utf-8")
    except (KeyError, UnicodeError):
        return s


def repair(body):
    """Decode UTF-8-as-cp1252 sequences until nothing changes (text encoded twice needs two passes; at most 3)."""
    for _ in range(3):
        new = SEQ.sub(fix_seq, body)
        if new == body:
            break
        body = new
    return body


def ascii_skeleton(s):
    return "".join(ch for ch in s if ord(ch) < 128)


def decode_mixed(b):
    """UTF-8 where valid; any byte that cannot be UTF-8 is read as cp1252 (latin-1 for the five undefined bytes)."""
    out, i, bad = [], 0, 0
    while i < len(b):
        try:
            out.append(b[i:].decode("utf-8"))
            break
        except UnicodeDecodeError as e:
            out.append(b[i:i + e.start].decode("utf-8"))
            x = b[i + e.start]
            out.append(CP.get(x, bytes([x]).decode("latin-1")))
            bad += 1
            i += e.start + 1
    return "".join(out), bad


rows = []
for p in sorted(RAW.glob("*/*/*.md")):
    rel = p.relative_to(ROOT).as_posix()
    b = p.read_bytes()
    text, bad = decode_mixed(b)
    m = re.search(r"\r?\n---\r?\n", text)             # files keep their own line endings (some are CRLF)
    head, sep, body = (text[:m.start()], m.group(), text[m.end():]) if m else (text, "", "")
    marks = len(MARK.findall(body))
    if not bad and not marks:
        continue
    fixed_body = repair(body)
    left = len(RESIDUAL.findall(fixed_body))
    same_ascii = ascii_skeleton(fixed_body) == ascii_skeleton(body)
    fffd = body.count("�")
    kinds = [k for k, on in (("non_utf8", bad), ("mojibake", marks)) if on]
    if marks and (left or not same_ascii):
        decision = "requires_review"
        reason = (f"{left} marker(s) remain after deterministic decoding (U+FFFD in body: {fffd}): a byte of the original "
                  "sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space "
                  "('vis-Ã -vis'), so the original character cannot be recovered with certainty")
    else:
        decision = "repaired_copy"
        reason = []
        if bad:
            reason.append(f"{bad} non-UTF-8 byte(s) decoded as cp1252")
        if marks:
            reason.append(f"{marks} marker(s); every UTF-8-as-cp1252 sequence decoded; ASCII text identical")
        reason = "; ".join(reason)
    repaired = ""
    if decision == "repaired_copy":
        dst = OUT / p.relative_to(RAW)
        dst.parent.mkdir(parents=True, exist_ok=True)
        new = head + sep + fixed_body
        dst.write_bytes(new.encode("utf-8"))
        repaired = dst.relative_to(ROOT).as_posix()
    rows.append({"file": rel, "tier": rel.split("/")[3], "problem": "+".join(kinds), "non_utf8_bytes": bad,
                 "mojibake_markers": marks, "in_mojibake_scan": marks >= SCAN_THRESHOLD, "markers_after_repair": left,
                 "ascii_text_identical": same_ascii, "decision": decision, "reason": reason,
                 "original_sha256": hashlib.sha256(b).hexdigest(), "repaired_file": repaired,
                 "repaired_sha256": hashlib.sha256((OUT / p.relative_to(RAW)).read_bytes()).hexdigest() if repaired else ""})

LOG.parent.mkdir(parents=True, exist_ok=True)
with open(LOG, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
scan = [r for r in rows if r["in_mojibake_scan"]]
print("files logged", len(rows), "| in mojibake_scan.py set", len(scan),
      "| of those repaired_copy", sum(r["decision"] == "repaired_copy" for r in scan),
      "requires_review", sum(r["decision"] == "requires_review" for r in scan))
print("non-UTF-8 files", sum(r["non_utf8_bytes"] > 0 for r in rows), "| below-threshold mojibake files",
      sum(0 < r["mojibake_markers"] < SCAN_THRESHOLD for r in rows))
