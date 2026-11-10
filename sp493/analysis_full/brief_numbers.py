"""Numbers for the one-page brief (Friday Nov 13 call with Prof. Schloetzer). Aggregates only, no transcript text.

Reads   sp493/analysis_full/call_measures.csv, summary_pre_post.csv, mag7_word_share.csv, sentences.csv.gz,
        source_agreement_summary.csv (if present), sp493/universe.csv, sp493/validation/sample_key.csv (if present)
Writes  sp493/analysis_full/brief_numbers.json
Groups  "Mag 7"            sentence-unit calls in earnings_calls_canonical_extended (Amazon's Whisper units excluded,
                           as in summarize.py)
        "S&P 493 tech"     GICS Information Technology sector (72 firms)
        "S&P 493 non-tech" every other sector
Usage: python sp493/analysis_full/brief_numbers.py
"""
import collections
import csv
import gzip
import json
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import summarize as sm  # noqa: E402

csv.field_size_limit(10 ** 8)
SEED, REPS = 20261107, 1000
PRE_LAST = "2022Q3"          # last calendar quarter whose calls all predate 2022-11-30


def f(x):
    return float(x) if x not in ("", None) else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def boot(rows, measure, key="ticker"):
    """Firm-bootstrap 95% CI of post-minus-pre mean (rows carry 'post' 0/1)."""
    by = collections.defaultdict(lambda: ([], []))
    for r in rows:
        if r[measure] is not None:
            by[r[key]][r["post"]].append(r[measure])
    firms = list(by)
    rng = random.Random(SEED)
    d = []
    for _ in range(REPS):
        pre, post = [], []
        for k in (rng.choice(firms) for _ in firms):
            pre += by[k][0]
            post += by[k][1]
        if pre and post:
            d.append(mean(post) - mean(pre))
    d.sort()
    return d[int(0.025 * len(d))], d[int(0.975 * len(d)) - 1]


def load():
    sector = {r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
    sp = []
    for r in csv.DictReader(open(HERE / "call_measures.csv", encoding="utf-8")):
        if r["ai_share"] == "":
            continue
        sp.append({"group": "S&P 493 tech" if sector.get(r["ticker"]) == "Information Technology" else "S&P 493 non-tech",
                   "ticker": r["ticker"], "q": sm.qkey(r["calendar_year"], r["calendar_quarter"]),
                   "post": int(r["post_chatgpt"]), "tier": r["source_tier"],
                   "ai_share": f(r["ai_share"]), "ai_core_share": f(r["ai_core_share"]),
                   "ai_word_share": f(r["ai_word_share"]), "ai": int(r["ai"]), "ai_weak_only": int(r["ai_weak_only"]),
                   "prepared_only": r["prepared_remarks_only"] == "1"})
    m7 = []
    for r in csv.DictReader(open(HERE / "mag7_word_share.csv", encoding="utf-8")):
        if r["units_comparable_to_sentences"] != "1" or r["ai_share"] == "":
            continue
        q = sm.qkey(r["calendar_year"], r["calendar_quarter"])
        m7.append({"group": "Mag 7", "ticker": r["company"], "q": q, "post": int(q > PRE_LAST), "tier": "mag7",
                   "ai_share": f(r["ai_share"]), "ai_core_share": f(r.get("ai_core_share")),
                   "ai_word_share": f(r["ai_word_share"]), "ai": int(r["ai_units"]),
                   "ai_weak_only": int(r["ai_units"]) - int(r.get("ai_core_units") or r["ai_units"]),
                   "prepared_only": False})
    return sp, m7


def by_quarter(rows, groups, measures=("ai_share", "ai_core_share")):
    out = []
    for g in groups:
        d = collections.defaultdict(list)
        for r in rows:
            if r["group"] == g:
                d[r["q"]].append(r)
        for q in sorted(d):
            out.append({"group": g, "quarter": q, "calls": len(d[q]),
                        **{m: round(100 * mean([r[m] for r in d[q]]), 4) for m in measures}})
    return out


def pre_post(rows, label, measures=("ai_share", "ai_core_share", "ai_word_share"), ci=True):
    out = []
    pre = [r for r in rows if not r["post"]]
    post = [r for r in rows if r["post"]]
    for m in measures:
        a, b = mean([r[m] for r in pre]), mean([r[m] for r in post])
        if a is None or b is None:
            continue
        lo, hi = boot(rows, m) if ci else (None, None)
        out.append({"subset": label, "measure": m, "calls_pre": len(pre), "calls_post": len(post),
                    "firms": len({r["ticker"] for r in rows}), "pre_pct": round(100 * a, 3), "post_pct": round(100 * b, 3),
                    "diff_pp": round(100 * (b - a), 3), "ci_lo_pp": None if lo is None else round(100 * lo, 3),
                    "ci_hi_pp": None if hi is None else round(100 * hi, 3), "ratio": round(b / a, 2) if a else None})
    return out


def within_firm(rows, measure="ai_share", same_tier=False):
    """Per firm: post mean minus pre mean. same_tier: only calls of the firm's most common tier present in both."""
    by = collections.defaultdict(list)
    for r in rows:
        by[r["ticker"]].append(r)
    diffs = []
    for t, rs in by.items():
        if same_tier:
            tiers = collections.Counter(r["tier"] for r in rs if r["post"]) & collections.Counter(r["tier"] for r in rs if not r["post"])
            if not tiers:
                continue
            tier = tiers.most_common(1)[0][0]
            rs = [r for r in rs if r["tier"] == tier]
        a = mean([r[measure] for r in rs if not r["post"]])
        b = mean([r[measure] for r in rs if r["post"]])
        if a is not None and b is not None:
            diffs.append(b - a)
    return {"firms": len(diffs), "share_up": round(sum(d > 0 for d in diffs) / len(diffs), 3) if diffs else None,
            "share_down": round(sum(d < 0 for d in diffs) / len(diffs), 3) if diffs else None,
            "median_change_pp": round(100 * statistics.median(diffs), 3) if diffs else None,
            "mean_change_pp": round(100 * mean(diffs), 3) if diffs else None}


def weak_terms(sector):
    """Weak-only share of AI sentences and the most common weak triggers, pre vs post, from sentences.csv.gz."""
    p = HERE / "sentences.csv.gz"
    if not p.exists():
        return None
    out = {}
    cnt = {k: collections.Counter() for k in ("pre", "post")}
    tot = collections.Counter()
    weak = collections.Counter()
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for u in csv.DictReader(fh):
            if u["kind"] != "ai":
                continue
            per = "post" if u["post_chatgpt"] == "1" else "pre"
            grp = "tech" if sector.get(u["ticker"]) == "Information Technology" else "non-tech"
            tot[(per, grp)] += 1
            if u["uncertain"] == "1":
                weak[(per, grp)] += 1
                for t in u["terms"].split(";"):
                    if t:
                        cnt[per][t] += 1
    for per in ("pre", "post"):
        for grp in ("tech", "non-tech"):
            out[f"weak_only_share_{per}_{grp}"] = round(weak[(per, grp)] / tot[(per, grp)], 3) if tot[(per, grp)] else None
        out[f"weak_only_share_{per}"] = round(sum(weak[(per, g)] for g in ("tech", "non-tech")) /
                                              max(1, sum(tot[(per, g)] for g in ("tech", "non-tech"))), 3)
        n = sum(weak[(per, g)] for g in ("tech", "non-tech"))
        out[f"top_weak_terms_{per}"] = [{"term": t, "sentences": c, "share_of_weak": round(c / n, 3)}
                                        for t, c in cnt[per].most_common(8)] if n else []
    return out


def main():
    sector = {r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
    sp, m7 = load()
    allrows = sp + m7
    groups = ["Mag 7", "S&P 493 tech", "S&P 493 non-tech"]
    res = {"coverage": {"sp493_calls": len(sp), "sp493_firms": len({r["ticker"] for r in sp}),
                        "sp493_tech_firms": len({r["ticker"] for r in sp if r["group"] == "S&P 493 tech"}),
                        "mag7_calls": len(m7), "by_tier": dict(collections.Counter(r["tier"] for r in sp))},
           "by_quarter": by_quarter(allrows, groups),
           "by_quarter_tier": [], "pre_post": [], "within_source": [], "within_firm": {}}
    for tier in ("official", "fool", "secondary", "machine"):
        rs = [r for r in sp if r["tier"] == tier]
        for row in by_quarter([dict(r, group=tier) for r in rs], [tier], ("ai_share",)):
            res["by_quarter_tier"].append(row)
        if any(r["post"] for r in rs) and any(not r["post"] for r in rs):
            res["within_source"] += pre_post(rs, tier, ("ai_share", "ai_core_share"))
    for g in groups:
        res["pre_post"] += pre_post([r for r in allrows if r["group"] == g], g, ci=g != "Mag 7")
    res["pre_post"] += pre_post(sp, "S&P 493 all")
    res["pre_post"] += pre_post([r for r in sp if not r["prepared_only"]], "S&P 493 excl. prepared-remarks-only",
                                ("ai_share",))
    for g in ("S&P 493 tech", "S&P 493 non-tech"):
        rs = [r for r in sp if r["group"] == g]
        res["within_firm"][g] = {"all_sources": within_firm(rs), "same_source_tier": within_firm(rs, same_tier=True),
                                 "core_only_all_sources": within_firm(rs, "ai_core_share")}
    res["weak_terms"] = weak_terms(sector)
    ag = HERE / "source_agreement_summary.csv"
    res["agreement"] = list(csv.DictReader(open(ag, encoding="utf-8"))) if ag.exists() else None
    key = ROOT / "sp493" / "validation" / "sample_key.csv"
    if key.exists():
        k = list(csv.DictReader(open(key, encoding="utf-8")))
        res["sample"] = {"units": len(k), "firms": len({r["ticker"] for r in k}),
                         "by_filter_tier": dict(collections.Counter(r.get("filter_tier", "") for r in k)),
                         "by_source": dict(collections.Counter(r.get("source_tier", "") for r in k)),
                         "by_period": dict(collections.Counter(r.get("period", "") for r in k))}
    (HERE / "brief_numbers.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for r in res["pre_post"]:
        print(r)
    print(json.dumps(res["within_firm"], indent=1))
    print(json.dumps(res["within_source"], indent=1))
    print(json.dumps(res["weak_terms"], indent=1))


if __name__ == "__main__":
    main()
