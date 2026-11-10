"""B4 summaries + B5 word-based AI share.

Reads   sp493/analysis_full/call_measures.csv (from run_measure.py) and the Mag 7 raw transcripts listed in
        earnings_calls_canonical_extended/earnings_call_call_units.csv.
Writes  sp493/analysis_full/
          summary_by_quarter.csv   S&P 493 call-mean AI shares by calendar quarter x source tier
          summary_pre_post.csv     before vs after ChatGPT (2022-11-30), firm-bootstrap 95% CIs, with and without
                                   the prepared-remarks-only rows
          mag7_word_share.csv      Mag 7 per call: sentence share and word share (word share includes Amazon,
                                   whose Whisper units are not sentences)
          word_vs_sentence.csv     both measures by quarter, S&P 493 and Mag 7, indexed to the pre-ChatGPT mean
          fig_word_vs_sentence.png
The S&P 493 numbers cover only the calls whose transcript text is on this machine (see missing_files.csv);
COVERAGE.txt states exactly how many.
Usage: python sp493/analysis_full/summarize.py
"""
import collections
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import filter_earnings_calls as fec  # noqa: E402
import run_measure as rm  # noqa: E402

OUT = ROOT / "sp493" / "analysis_full"
MEASURES = ("ai_share", "ai_core_share", "ai_word_share")
SEED, REPS = 20261107, 1000


def qkey(y, q):
    return f"{int(y)}Q{int(q)}"


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def firm_boot_diff(rows, measure):
    """95% CI of (post mean - pre mean) resampling firms."""
    by = collections.defaultdict(lambda: ([], []))
    for r in rows:
        by[r["ticker"]][int(r["post_chatgpt"])].append(float(r[measure]))
    firms = list(by)
    rng = random.Random(SEED)
    diffs = []
    for _ in range(REPS):
        pre, post = [], []
        for f in (rng.choice(firms) for _ in firms):
            pre += by[f][0]
            post += by[f][1]
        if pre and post:
            diffs.append(mean(post) - mean(pre))
    diffs.sort()
    return diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]


def sp493():
    rows = [r for r in csv.DictReader(open(OUT / "call_measures.csv", encoding="utf-8")) if r["ai_share"] != ""]
    q = collections.defaultdict(list)
    for r in rows:
        for tier in ("all", r["source_tier"]):
            q[(qkey(r["calendar_year"], r["calendar_quarter"]), tier)].append(r)
    with open(OUT / "summary_by_quarter.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["quarter", "source_tier", "calls"] + [f"mean_{m}_pct" for m in MEASURES])
        for (qq, tier), rs in sorted(q.items()):
            w.writerow([qq, tier, len(rs)] + [round(100 * mean([float(r[m]) for r in rs]), 4) for m in MEASURES])
    out = []
    subsets = {"all calls": rows, "excl. prepared-remarks-only": [r for r in rows if r["prepared_remarks_only"] == "0"]}
    for tier in sorted({r["source_tier"] for r in rows}):
        subsets[f"tier: {tier}"] = [r for r in rows if r["source_tier"] == tier]
    for name, rs in subsets.items():
        pre = [r for r in rs if r["post_chatgpt"] == "0"]
        post = [r for r in rs if r["post_chatgpt"] == "1"]
        for m in MEASURES:
            a, b = mean([float(r[m]) for r in pre]), mean([float(r[m]) for r in post])
            lo, hi = firm_boot_diff(rs, m) if pre and post else (float("nan"), float("nan"))
            out.append({"subset": name, "measure": m, "calls_pre": len(pre), "calls_post": len(post),
                        "firms": len({r["ticker"] for r in rs}), "pre_mean_pct": round(100 * a, 4),
                        "post_mean_pct": round(100 * b, 4), "diff_pp": round(100 * (b - a), 4),
                        "diff_ci_lo_pp": round(100 * lo, 4), "diff_ci_hi_pp": round(100 * hi, 4),
                        "ratio": round(b / a, 3) if a else ""})
    with open(OUT / "summary_pre_post.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return rows


def mag7():
    """Sentence and word AI share per Mag 7 call, from the raw files, with the filter's own parsers."""
    out = []
    for r in csv.DictReader(open(ROOT / "earnings_calls_canonical_extended" / "earnings_call_call_units.csv",
                                 encoding="utf-8")):
        p = ROOT / r["source_file"]
        if not p.exists():
            p = ROOT / "earnings_calls_pre2022_extra" / r["company"] / Path(r["source_file"]).name
        _, stats, units = fec.process_file(p, r["company"])
        machine = stats["format"] in fec.MACHINE_FORMATS
        words = sum(len(rm.WORD.findall(u["text"])) for u in units)
        aiw = sum(rm.ai_word_count(u["text"], machine) for u in units)
        n = len(units)
        core = stats["ai"] - stats["flag_counts"].get("uncertain", 0)      # AI units with a core term
        out.append({"call_id": r["call_id"], "company": r["company"], "calendar_year": r["calendar_year"],
                    "calendar_quarter": r["calendar_quarter"], "unit_type": r["unit_type"],
                    "units_comparable_to_sentences": r["units_comparable_to_sentences"],
                    "units": n, "ai_units": stats["ai"], "ai_core_units": core, "words": words, "ai_words": aiw,
                    "ai_share": round(stats["ai"] / n, 6) if n else "",
                    "ai_core_share": round(core / n, 6) if n else "",
                    "ai_word_share": round(aiw / words, 6) if words else "",
                    "source": "approved" if "pre2022_extra" not in str(p) else "pre2022_extra (unapproved source)"})
    with open(OUT / "mag7_word_share.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


def indexed(series, pre_keys):
    base = mean([series[k] for k in pre_keys if k in series])
    return {k: v / base for k, v in series.items()} if base else {}


def comparison(sp, m7):
    quarters = sorted({qkey(r["calendar_year"], r["calendar_quarter"]) for r in sp} |
                      {qkey(r["calendar_year"], r["calendar_quarter"]) for r in m7})
    pre = [q for q in quarters if q <= "2022Q3"]
    series = {}

    def qmean(rows, measure, keep=lambda r: True):
        d = collections.defaultdict(list)
        for r in rows:
            if keep(r) and r[measure] != "":
                d[qkey(r["calendar_year"], r["calendar_quarter"])].append(float(r[measure]))
        return {k: mean(v) for k, v in d.items()}
    series[("S&P 493 (calls on this machine)", "sentence")] = qmean(sp, "ai_share")
    series[("S&P 493 (calls on this machine)", "word")] = qmean(sp, "ai_word_share")
    series[("Mag 7", "sentence")] = qmean(m7, "ai_share", lambda r: r["units_comparable_to_sentences"] == "1")
    series[("Mag 7", "word")] = qmean(m7, "ai_word_share")          # every call, Amazon included
    series[("Mag 7 excl. Amazon", "word")] = qmean(m7, "ai_word_share", lambda r: r["company"] != "amazon")
    rows = []
    for (grp, meas), s in series.items():
        idx = indexed(s, pre)
        for q in quarters:
            if q in s:
                rows.append({"group": grp, "measure": meas, "quarter": q, "mean_share_pct": round(100 * s[q], 4),
                             "index_vs_pre_chatgpt": round(idx.get(q, float("nan")), 3)})
    with open(OUT / "word_vs_sentence.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return series, quarters, pre


def figure(series, quarters, pre):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid, surface = "#0b0b0b", "#898781", "#e1e0d9", "#fcfcfb"
    color = {"sentence": "#2a78d6", "word": "#eb6834"}          # categorical slots 1-2, validated (light)
    groups = ["S&P 493 (calls on this machine)", "Mag 7"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=False, facecolor=surface)
    x = {q: i for i, q in enumerate(quarters)}
    for ax, grp in zip(axes, groups):
        ax.set_facecolor(surface)
        for meas in ("sentence", "word"):
            idx = indexed(series[(grp, meas)], pre)
            ks = [q for q in quarters if q in idx]
            ax.plot([x[q] for q in ks], [idx[q] for q in ks], color=color[meas], lw=2, marker="o", ms=4,
                    label={"sentence": "AI sentences / all sentences", "word": "AI words / all words"}[meas])
            ax.annotate({"sentence": "sentences", "word": "words"}[meas], (x[ks[-1]], idx[ks[-1]]),
                        xytext=(6, 0), textcoords="offset points", color=ink, fontsize=9, va="center")
        ax.axhline(1, color=muted, lw=1, ls=":")
        ax.axvline(x["2022Q3"] + 0.5, color=muted, lw=1)
        lo, hi = ax.get_ylim()
        ax.text(x["2022Q3"] + 0.6, lo + 0.04 * (hi - lo), "ChatGPT, 30 Nov 2022", color=muted, fontsize=8, va="bottom")
        ax.set_title(grp + (" (word line includes Amazon)" if grp == "Mag 7" else ""), loc="left", fontsize=11, color=ink)
        ax.set_xticks(range(0, len(quarters), 2))
        ax.set_xticklabels(quarters[::2], rotation=45, fontsize=8, color=muted)
        ax.tick_params(axis="y", labelcolor=muted, labelsize=8)
        ax.grid(axis="y", color=grid, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(muted)
        ax.set_ylabel("multiple of pre-ChatGPT mean", color=muted, fontsize=9)
        ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("Sentence-based vs word-based AI share, indexed to each measure's pre-ChatGPT mean",
                 x=0.01, ha="left", fontsize=12, color=ink)
    fig.text(0.01, 0.01, "Call-average shares by calendar quarter. S&P 493: only transcripts on this machine "
             "(third-party text pending). Mag 7 sentence line: punctuated sources only.", fontsize=8, color=muted)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(OUT / "fig_word_vs_sentence.png", dpi=160, facecolor=surface)


def main():
    sp = sp493()
    m7 = mag7()
    series, quarters, pre = comparison(sp, m7)
    figure(series, quarters, pre)
    missing = list(csv.DictReader(open(OUT / "missing_files.csv", encoding="utf-8")))
    note = (f"call_measures.csv covers {len(sp)} complete company-quarters whose transcript is on this machine; "
            f"{len(missing)} more are complete in the ledger but their text is not here "
            f"({dict(collections.Counter(m['source_tier'] for m in missing))}). Rerun run_measure.py and this "
            f"script after copying the private transcript repo into sp493/ to cover all of them.\n")
    (OUT / "COVERAGE.txt").write_text(note, encoding="utf-8")
    print(note)


if __name__ == "__main__":
    main()
