"""B9: one-page coverage summary for the professor update.

Reads   sp493/coverage/full_transcript_coverage.csv
Writes  sp493/coverage/summary_for_prof.md
        sp493/coverage/figures/source_mix_by_quarter.png
Usage: python sp493/coverage/make_prof_summary.py
"""
import collections
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COV = ROOT / "sp493" / "coverage"
FIG = COV / "figures"
COMPLETE = {"new_complete", "existing_complete"}
SOURCES = ["Motley Fool", "MarketBeat", "ROIC", "Other secondary", "Official company text", "Machine (official audio)"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]   # categorical slots 1-6, validated
REASONS = {"unavailable_online": "No open transcript found anywhere searched",
           "audio_available": "Official audio exists, not yet transcribed",
           "partial_only": "Partial transcript only (e.g. prepared remarks or Q&A missing)",
           "quarantined": "Only candidate file quarantined (wrong company or rewritten text)",
           "requires_review": "Needs a human decision",
           "needs_manual_obtainment": "Needs manual obtainment"}


def source(r):
    q = r["transcript_quality"]
    if q == "official_verbatim":
        return "Official company text"
    if q == "official_machine_transcript":
        return "Machine (official audio)"
    t = (r["source_publisher"] + " " + r["source_url"] + " " + r["canonical_file"]).lower()
    if "fool" in t or "/earnings_calls/" in t:
        return "Motley Fool"
    if "marketbeat" in t:
        return "MarketBeat"
    if "roic" in t:
        return "ROIC"
    return "Other secondary"


def main():
    rows = list(csv.DictReader(open(COV / "full_transcript_coverage.csv", encoding="utf-8")))
    elig = [r for r in rows if r["eligibility_status"] == "eligible"]
    done = [r for r in elig if r["coverage_status"] in COMPLETE]
    opened = [r for r in elig if r["coverage_status"] not in COMPLETE]
    years = sorted({r["calendar_year"] for r in rows})
    quarters = sorted({(int(r["calendar_year"]), int(r["calendar_quarter"])) for r in rows})
    by_year = collections.defaultdict(collections.Counter)
    for r in elig:
        by_year[r["calendar_year"]]["eligible"] += 1
        by_year[r["calendar_year"]]["complete" if r in done else "open"] += 1
        if r in done:
            by_year[r["calendar_year"]][source(r)] += 1
    src = collections.Counter(source(r) for r in done)
    ineligible = collections.Counter(r["eligibility_status"] for r in rows if r["eligibility_status"] != "eligible")

    md = [f"# S&P 493 transcript coverage (ledger as of this commit)",
          "",
          f"**{len(done):,} of {len(elig):,} eligible company-quarters ({100 * len(done) / len(elig):.1f}%) have a "
          f"complete transcript; {len(opened)} are open.**",
          "",
          f"The panel is 493 firms × 22 calendar quarters (2021 Q1 to 2026 Q2), which is {len(rows):,} slots. "
          f"{sum(ineligible.values())} slots are not eligible: "
          + ", ".join(f"{v} {k.replace('_', ' ')}" for k, v in ineligible.most_common()) + ".",
          "",
          "## Complete transcripts by source",
          "",
          "| Source | Transcripts | Share |", "|---|---:|---:|"]
    md += [f"| {s} | {src[s]:,} | {100 * src[s] / len(done):.1f}% |" for s in SOURCES]
    md += ["",
           "Most MarketBeat, ROIC and stockanalysis text traces back to one provider, Quartr. Machine "
           "transcripts are reported separately and never counted as verbatim.",
           "",
           "## By year",
           "",
           "| Year | Eligible | Complete | Open | " + " | ".join(SOURCES) + " |",
           "|---|---:|---:|---:|" + "---:|" * len(SOURCES)]
    for y in years:
        c = by_year[y]
        md.append(f"| {y} | {c['eligible']:,} | {c['complete']:,} | {c['open']} | "
                  + " | ".join(f"{c[s]:,}" for s in SOURCES) + " |")
    md += ["",
           "**The source mix shifts over time.** Fool supplies most of 2021 and almost nothing after 2024, so any "
           "change in measured AI talk around 2025 has to be checked within source tiers.",
           "",
           "![Source mix by quarter](figures/source_mix_by_quarter.png)",
           "",
           f"## The {len(opened)} open slots, grouped by reason",
           ""]
    grouped = collections.defaultdict(list)
    for r in opened:
        grouped[r["coverage_status"]].append(r)
    for status, rs in sorted(grouped.items(), key=lambda kv: -len(kv[1])):
        firms = collections.Counter(r["ticker"] for r in rs)
        md.append(f"**{REASONS.get(status, status)}: {len(rs)}**")
        md.append("")
        md.append(", ".join(f"{t} ({n})" if n > 1 else t for t, n in firms.most_common()))
        md.append("")
    md += ["Every open slot, with what was searched and the next step, is in `manual_obtainment_queue.csv` and "
           "`transcripts_missing_by_quarter.md`."]
    (COV / "summary_for_prof.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid, surface = "#0b0b0b", "#898781", "#e1e0d9", "#fcfcfb"
    per_q = collections.defaultdict(collections.Counter)
    for r in done:
        per_q[(int(r["calendar_year"]), int(r["calendar_quarter"]))][source(r)] += 1
    FIG.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 4.8), facecolor=surface)
    ax.set_facecolor(surface)
    xs = range(len(quarters))
    bottom = [0] * len(quarters)
    for s, col in zip(SOURCES, COLORS):
        vals = [100 * per_q[q][s] / max(1, sum(per_q[q].values())) for q in quarters]
        ax.bar(xs, vals, bottom=bottom, color=col, width=0.8, label=s, edgecolor=surface, linewidth=2)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"{y}Q{q}" for y, q in quarters], rotation=45, fontsize=8, color=muted)
    ax.set_ylabel("% of complete transcripts in the quarter", color=muted, fontsize=9)
    ax.tick_params(axis="y", labelcolor=muted, labelsize=8)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color=grid, lw=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(muted)
    ax.legend(frameon=False, fontsize=8, ncol=6, loc="upper left", bbox_to_anchor=(0, 1.12))
    ax.set_title("Where each quarter's transcripts come from", loc="left", fontsize=12, color=ink, pad=28)
    fig.text(0.01, 0.01, f"{len(done):,} complete transcripts, S&P 500 excluding the Mag 7. Table view in "
             "summary_for_prof.md.", fontsize=8, color=muted)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG / "source_mix_by_quarter.png", dpi=160, facecolor=surface)
    print(f"{len(done)} complete of {len(elig)} eligible; {len(opened)} open; wrote summary_for_prof.md and figure")


if __name__ == "__main__":
    main()
