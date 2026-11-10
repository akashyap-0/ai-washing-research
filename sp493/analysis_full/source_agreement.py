"""Do third-party transcripts match the company's own text? (agreement test for the Nov 13 brief)

For calls held in two versions, compare the texts word by word and compare what the unchanged AI filter finds in each.

Pairs used
  official vs ROIC (fetched)   calls whose canonical file is the company's own transcript; the ROIC page for the same
                               call is fetched with the project's polite fetcher (fetch_tools.cached_get: >= 5 s between
                               requests, generic user agent, no login) and saved local-only under agreement_raw/
  official (partial) vs ROIC   ledger slots whose official file covers only part of the call (prepared remarks); the
                               ROIC file is the canonical one. Only "is the official text found in the ROIC text"
                               is meaningful here.
  official vs Fool Tier A      canonical official, Fool old-layout page kept as an alternate
  official vs Fool Tier B      canonical official, Fool 2025+ LLM-layout page kept as an alternate (excluded from the
                               corpus; shown to size the problem)
  Fool Tier A vs Quartr site   two third-party versions of the same call (neither is ground truth)

Metrics per pair (both texts are first cut into units exactly as run_measure.measure does)
  raw_word_recall  share of the reference's words found, in order, in the other text (difflib matching blocks)
  word_recall      the same after removing, from both texts alike, FactSet running page headers (which the filter's
                   FactSet parser leaves inside sentences) and spoken fillers (um, uh, "you know", "kind of", "sort
                   of", "I mean"), which edited "corrected" transcripts drop and raw ones keep
  word_precision   share of the other text's words found, in order, in the reference text (same cleaning)
  ai / ai_core     AI units (any / core-term) in each version; shares are per unit, as in call_measures.csv
  ai_sent_found    share of the reference's AI sentences with >= 90% of their words matched in the other text
  ai_sent_flagged  share of the reference's AI sentences whose matched words fall in a unit the filter also flags
                   as AI in the other text (other_ai_sent_flagged_in_ref: the same in the other direction)

Writes  sp493/analysis_full/source_agreement_pairs.csv     one row per pair (numbers only; committed)
        sp493/analysis_full/source_agreement_summary.csv   medians and means by pair type
        sp493/analysis_full/agreement_raw/                 fetched ROIC text: LOCAL ONLY (git-excluded)
Usage: python sp493/analysis_full/source_agreement.py [--fetch-firms 40] [--no-fetch]
"""
import argparse
import collections
import csv
import difflib
import random
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "sp493"))
sys.path.insert(0, str(ROOT / "sp493" / "full_coverage"))
import run_measure as rm  # noqa: E402
import fetch_tools as ft  # noqa: E402
import sweep_secondary as sw  # noqa: E402

LEDGER = ROOT / "sp493" / "coverage" / "full_transcript_coverage.csv"
RAW = HERE / "agreement_raw"
COMPLETE = {"new_complete", "existing_complete"}
SEED = 20261109
TOK = re.compile(r"[a-z0-9]+")
U = sw.U


def kind(path, tags=""):
    p = path.lower()
    if "official_machine" in p:
        return "machine"
    if "official_text" in p:
        return "official_partial" if "partial" in tags else "official"
    if "earnings_calls_fool_llm" in p or "llm" in tags:
        return "fool_B"
    if "fool" in p or "/earnings_calls/" in p:
        return "fool_A"
    if "secondary_verbatim" in p:
        return "secondary"
    return "other"


def alternates(r):
    for a in r["alternate_files"].split(";"):
        m = re.match(r"(.+?)\s*\[(.*)\]\s*$", a.strip())
        if m:
            yield m.group(1).strip(), m.group(2)


def canonical_path(r):
    canon = r["canonical_file"].replace("\\", "/")
    use = (r.get("encoding_repaired_file") or "").replace("\\", "/") or canon
    return use if (ROOT / use).exists() else canon


def is_post(r):
    return rm.post_chatgpt(r)


def ledger_pairs(rows):
    """(pair_type, row, reference_path, other_path) for every two-version slot on disk."""
    out = []
    for r in rows:
        ck = kind(r["canonical_file"])
        if r["transcript_quality"] == "official_verbatim":
            ck = "official"
        cp = canonical_path(r)
        for ap, tags in alternates(r):
            if not (ROOT / ap).exists():
                continue
            ak = kind(ap, tags)
            if ck == "official" and ak == "secondary":
                out.append(("official vs Quartr site (ledger)", r, cp, ap))
            elif ck == "secondary" and ak == "official_partial":
                out.append(("official partial vs Quartr site", r, ap, cp))
            elif ck == "official" and ak == "fool_A":
                out.append(("official vs Fool Tier A", r, cp, ap))
            elif ck == "official" and ak == "fool_B":
                out.append(("official vs Fool Tier B (LLM layout)", r, cp, ap))
            elif ck == "fool_A" and ak == "secondary":
                out.append(("Fool Tier A vs Quartr site", r, cp, ap))
    return out


def fetch_roic(rows, n_firms):
    """One pre- and one post-ChatGPT official call per sampled firm; fetch the ROIC page for each. Returns pairs."""
    RAW.mkdir(parents=True, exist_ok=True)
    off = [r for r in rows if r["transcript_quality"] == "official_verbatim"]
    by = collections.defaultdict(lambda: ([], []))
    for r in off:
        by[r["ticker"]][is_post(r)].append(r)
    firms = sorted(t for t, (a, b) in by.items() if a and b)
    rng = random.Random(SEED)
    rng.shuffle(firms)
    pairs, log = [], []
    for tk in firms[:n_firms]:
        sym = tk.replace(".", "-")
        lst = f"https://www.roic.ai/quote/{sym}/transcripts"
        st, page, _ = ft.cached_get(lst)
        links = set(re.findall(rf"/quote/{re.escape(sym)}/transcripts/(\d{{4}})-year/(\d)-quarter", page)) if st == 200 else set()
        log.append((tk, "", "listing", st, len(links)))
        if st != 200 or not links:
            continue
        for slots in by[tk]:
            r = rng.choice(slots)
            y, q = int(r["calendar_year"]), int(r["calendar_quarter"])
            dest = RAW / f"{tk}_{y}Q{q}_roic.md"
            if dest.exists():
                pairs.append(("official vs ROIC (fetched)", r, canonical_path(r), str(dest.relative_to(ROOT))))
                continue
            for fy, fq in sw.fiscal_candidates(r["fiscal_period_label"], y, q, int(U[tk]["fye_month"])):
                if (str(fy), str(fq)) not in links:
                    continue
                url = f"https://www.roic.ai/quote/{sym}/transcripts/{fy}-year/{fq}-quarter"
                st, page, _ = ft.cached_get(url)
                d = ft.extract_roic(page) if st == 200 else {"title": "", "turns": []}
                if not d["turns"]:
                    log.append((tk, f"{y}Q{q}", "no text", st, 0))
                    continue
                body = ft.render_roic(d["turns"])
                cd = sw.parse_date(d["title"])
                qc, maps, fails = sw.accept(body, tk, cd, y, q)
                if fails:
                    log.append((tk, f"{y}Q{q}", "rejected " + ",".join(fails), st, qc["words"]))
                    continue
                dest.write_text(f"Ticker: {tk}\nSource URL: {url}\nPage title: {d['title'][:160]}\n---\n" + body,
                                encoding="utf-8")
                log.append((tk, f"{y}Q{q}", "saved", st, qc["words"]))
                pairs.append(("official vs ROIC (fetched)", r, canonical_path(r), str(dest.relative_to(ROOT))))
                break
            if st in ft.REFUSAL or "www.roic.ai" in ft.BLOCKED_HOSTS:
                print("ROIC refused requests; stopping the fetch", flush=True)
                return pairs, log
    return pairs, log


def units_of(path, tk):
    folder = U[tk]["folder"] if "agreement_raw" in path else Path(path).parent.name
    m, units = rm.measure(ROOT / path, folder)
    return m, units


def norm(s):
    return " ".join(TOK.findall(s.lower()))


FURNITURE = re.compile(r"(?:\d{1,3}\s+)?Copyright\s*\S?\s*2001\s*-\s*20\d\d,?\s*FactSet CallStreet,?\s*LLC.{0,300}?"
                       r"\d{1,2}-[A-Z][a-z]{2}-20\d\d"                      # FactSet running page header
                       r"|\[?\b\d{1,2}:\d\d:\d\d\b\]?", re.S)               # MarketBeat-style [hh:mm:ss] timestamps
FILLER_1 = {"um", "uh", "er", "ah", "hmm", "mm"}
FILLER_2 = {("you", "know"), ("kind", "of"), ("sort", "of"), ("i", "mean")}


def clean_tokens(text):
    """Lower-case word tokens with page furniture and spoken fillers removed (applied to both versions alike)."""
    t = TOK.findall(FURNITURE.sub(" ", text).lower())
    out, i = [], 0
    while i < len(t):
        if t[i] in FILLER_1:
            i += 1
            continue
        if i + 1 < len(t) and (t[i], t[i + 1]) in FILLER_2:
            i += 2
            continue
        out.append(t[i])
        i += 1
    return out


def tokens_with_units(units):
    toks, owner = [], []
    for k, u in enumerate(units):
        for w in clean_tokens(u["text"]):
            toks.append(w)
            owner.append(k)
    return toks, owner


def alignment(a, b):
    """Map index in a -> index in b for words matched in order (difflib matching blocks, no junk heuristic)."""
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    m = {}
    for bl in sm.get_matching_blocks():
        for k in range(bl.size):
            m[bl.a + k] = bl.b + k
    return m


def ai_carryover(u_ref, own_ref, u_oth, own_oth, match):
    """For each AI unit in the reference: is >= 90% of it matched in the other text, and does a matched word fall in
    a unit the filter also calls AI there?  Returns (n_ai, n_found, n_flagged)."""
    pos = collections.defaultdict(list)
    for i, k in enumerate(own_ref):
        pos[k].append(i)
    n = found = flagged = 0
    for k, u in enumerate(u_ref):
        if u["kind"] != "ai" or not pos[k]:
            continue
        n += 1
        hits = [match[i] for i in pos[k] if i in match]
        if len(hits) >= 0.9 * len(pos[k]):
            found += 1
        if any(u_oth[own_oth[j]]["kind"] == "ai" for j in hits):
            flagged += 1
    return n, found, flagged


def compare(ptype, r, ref_path, oth_path):
    tk = r["ticker"]
    m1, u1 = units_of(ref_path, tk)
    m2, u2 = units_of(oth_path, tk)
    raw1 = [w for u in u1 for w in TOK.findall(u["text"].lower())]
    raw2 = [w for u in u2 for w in TOK.findall(u["text"].lower())]
    raw_hit = len(alignment(raw1, raw2)) if raw1 and raw2 else 0
    t1, o1 = tokens_with_units(u1)
    t2, o2 = tokens_with_units(u2)
    fwd = alignment(t1, t2) if t1 and t2 else {}
    back = {j: i for i, j in fwd.items()}
    n1, f1, g1 = ai_carryover(u1, o1, u2, o2, fwd)
    n2, f2, g2 = ai_carryover(u2, o2, u1, o1, back)

    def share(m, k, d="units"):
        return round(m[k] / m[d], 6) if m[d] else ""
    return {"pair_type": ptype, "ticker": tk, "calendar_year": r["calendar_year"],
            "calendar_quarter": r["calendar_quarter"], "post_chatgpt": is_post(r),
            "ref_file": ref_path, "other_file": oth_path,
            "ref_words": len(t1), "other_words": len(t2),
            "raw_word_recall": round(raw_hit / len(raw1), 4) if raw1 else "",
            "word_recall": round(len(fwd) / len(t1), 4) if t1 else "",
            "word_precision": round(len(fwd) / len(t2), 4) if t2 else "",
            "ref_units": m1["units"], "other_units": m2["units"],
            "ref_ai": m1["ai"], "other_ai": m2["ai"], "ref_ai_core": m1["ai_core"], "other_ai_core": m2["ai_core"],
            "ref_ai_share": share(m1, "ai"), "other_ai_share": share(m2, "ai"),
            "ref_ai_core_share": share(m1, "ai_core"), "other_ai_core_share": share(m2, "ai_core"),
            "ref_ai_word_share": share(m1, "ai_words", "words"), "other_ai_word_share": share(m2, "ai_words", "words"),
            "ref_ai_sentences": n1,
            "ai_sent_found": round(f1 / n1, 4) if n1 else "",
            "ai_sent_flagged": round(g1 / n1, 4) if n1 else "",
            "other_ai_sentences": n2,
            "other_ai_sent_in_ref": round(f2 / n2, 4) if n2 else "",
            "other_ai_sent_flagged_in_ref": round(g2 / n2, 4) if n2 else "",
            "ref_parser": m1["parser"], "other_parser": m2["parser"]}


def med(xs):
    xs = [float(x) for x in xs if x != ""]
    return round(statistics.median(xs), 4) if xs else ""


def avg(xs):
    xs = [float(x) for x in xs if x != ""]
    return round(sum(xs) / len(xs), 6) if xs else ""


def summarize(rows):
    out = []
    for ptype in sorted({r["pair_type"] for r in rows}):
        rs = [r for r in rows if r["pair_type"] == ptype]
        d = {"pair_type": ptype, "pairs": len(rs), "firms": len({r["ticker"] for r in rs}),
             "pre_chatgpt": sum(1 for r in rs if not r["post_chatgpt"]),
             "median_word_recall": med(r["word_recall"] for r in rs),
             "p10_word_recall": round(sorted(float(r["word_recall"]) for r in rs if r["word_recall"] != "")[len(rs) // 10], 4) if rs else "",
             "share_recall_ge_0.98": round(sum(1 for r in rs if r["word_recall"] != "" and float(r["word_recall"]) >= 0.98) / len(rs), 3),
             "median_word_precision": med(r["word_precision"] for r in rs),
             "ref_ai_sentences": sum(r["ref_ai_sentences"] for r in rs),
             "ai_sent_found": round(sum(r["ref_ai_sentences"] * float(r["ai_sent_found"]) for r in rs if r["ai_sent_found"] != "") / max(1, sum(r["ref_ai_sentences"] for r in rs)), 4),
             "ai_sent_flagged": round(sum(r["ref_ai_sentences"] * float(r["ai_sent_flagged"]) for r in rs if r["ai_sent_flagged"] != "") / max(1, sum(r["ref_ai_sentences"] for r in rs)), 4),
             "other_ai_sentences": sum(r["other_ai_sentences"] for r in rs),
             "other_ai_sent_flagged_in_ref": round(sum(r["other_ai_sentences"] * float(r["other_ai_sent_flagged_in_ref"]) for r in rs if r["other_ai_sent_flagged_in_ref"] != "") / max(1, sum(r["other_ai_sentences"] for r in rs)), 4),
             "median_raw_word_recall": med(r["raw_word_recall"] for r in rs)}
        for m in ("ai_share", "ai_core_share", "ai_word_share"):
            a, b = avg(r[f"ref_{m}"] for r in rs), avg(r[f"other_{m}"] for r in rs)
            d[f"mean_ref_{m}_pct"] = round(100 * a, 4) if a != "" else ""
            d[f"mean_other_{m}_pct"] = round(100 * b, 4) if b != "" else ""
            diffs = [abs(float(r[f"ref_{m}"]) - float(r[f"other_{m}"])) for r in rs if r[f"ref_{m}"] != "" and r[f"other_{m}"] != ""]
            d[f"mean_abs_diff_{m}_pp"] = round(100 * sum(diffs) / len(diffs), 4) if diffs else ""
        out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch-firms", type=int, default=40)
    ap.add_argument("--no-fetch", action="store_true")
    args = ap.parse_args()
    rm.check_filter_hash()
    rows = [r for r in csv.DictReader(open(LEDGER, encoding="utf-8"))
            if r["eligibility_status"] == "eligible" and r["coverage_status"] in COMPLETE]
    pairs = ledger_pairs(rows)
    if not args.no_fetch:
        fetched, log = fetch_roic(rows, args.fetch_firms)
        pairs += fetched
        with open(HERE / "source_agreement_fetch_log.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ticker", "slot", "step", "http_status", "links_or_words"])
            w.writerows(log)
    else:
        pairs += [("official vs ROIC (fetched)", r, canonical_path(r), str(p.relative_to(ROOT)))
                  for p in sorted(RAW.glob("*_roic.md"))
                  for r in rows if f"{r['ticker']}_{r['calendar_year']}Q{r['calendar_quarter']}_roic.md" == p.name]
    print(collections.Counter(p[0] for p in pairs), flush=True)
    res = []
    for i, p in enumerate(pairs, 1):
        res.append(compare(*p))
        if i % 50 == 0:
            print(f"  {i}/{len(pairs)}", flush=True)
    with open(HERE / "source_agreement_pairs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    summ = summarize(res)
    with open(HERE / "source_agreement_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0]))
        w.writeheader()
        w.writerows(summ)
    for d in summ:
        print(d)


if __name__ == "__main__":
    main()
