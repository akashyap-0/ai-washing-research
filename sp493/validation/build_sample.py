"""B6: stratified validation sample for the human coders (Prof. Schloetzer and an undergraduate).

Reads   sp493/analysis_full/sentences.csv.gz (every classified unit, from run_measure.py)
Writes  sp493/validation/
          sample.csv               what coders see: an opaque id (V0001...), firm, the sentence with one unit of
                                   context either side,
                                   blank label columns for two coders. LOCAL ONLY (git-excluded): holds transcript text.
          sample_key.csv           hidden strata and filter output per sampled unit, with sampling weights (committed)
          strata_population.csv   population count of every stratum cell (committed)

Strata (cells): period (pre/post 2022-11-30) x source tier (official / machine / fool / secondary) x filter tier
(core = AI with a core term; weak = AI from weak terms only; borderline = automation/infrastructure bucket;
none = not flagged). Each filter tier gets a fixed budget, spread evenly over its period x source cells (capped
at what a cell holds), with at most CELL_FIRM_CAP units from one firm in a cell. Units under MIN_WORDS words are
left out of the "none" tier (they cannot carry AI content) and recorded as such. Selection is deterministic:
each unit's order is a SHA-256 of seed + unit id.
Coders are blind to the filter tier, the matched terms and the quarter.
Usage: python sp493/validation/build_sample.py [--total 900] [--seed 20261107]
"""
import argparse
import collections
import csv
import gzip
import hashlib
import heapq
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SENT = ROOT / "sp493" / "analysis_full" / "sentences.csv.gz"
OUT = ROOT / "sp493" / "validation"
TIERS = ["core", "weak", "borderline", "none"]
BUDGET_SHARE = {"core": 0.20, "weak": 0.30, "borderline": 0.15, "none": 0.35}
SOURCES = ["official", "machine", "fool", "secondary"]
PERIODS = ["pre", "post"]
MIN_WORDS = 6
CELL_FIRM_CAP = 3
csv.field_size_limit(10 ** 7)


def filter_tier(u):
    if u["kind"] == "ai":
        return "weak" if u["uncertain"] == "1" else "core"
    return "borderline" if u["kind"] in ("auto", "infra") else "none"


def order_key(seed, uid):
    return hashlib.sha256(f"{seed}:{uid}".encode()).hexdigest()


def allocate(total, pop):
    """Spread each tier's budget evenly over its non-empty cells, never above what a cell can supply.
    pop here is each cell's capacity: units it can give under the per-firm cap (see main)."""
    alloc = {}
    for tier in TIERS:
        budget = round(total * BUDGET_SHARE[tier])
        cells = [(p, s, tier) for p in PERIODS for s in SOURCES if pop.get((p, s, tier), 0) > 0]
        want = {c: 0 for c in cells}
        while budget > 0 and cells:
            open_cells = [c for c in cells if want[c] < pop[c]]
            if not open_cells:
                break
            share = max(1, budget // len(open_cells))
            for c in open_cells:
                add = min(share, pop[c] - want[c], budget)
                want[c] += add
                budget -= add
                if budget == 0:
                    break
        alloc.update(want)
    return alloc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--total", type=int, default=900)
    ap.add_argument("--seed", type=int, default=20261107)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pop, short = collections.Counter(), collections.Counter()
    firms_in = collections.defaultdict(collections.Counter)
    heaps = collections.defaultdict(list)            # per cell: the 4,000 lowest order keys (candidates)
    with gzip.open(SENT, "rt", encoding="utf-8") as f:
        for u in csv.DictReader(f):
            tier = filter_tier(u)
            cell = ("post" if u["post_chatgpt"] == "1" else "pre", u["source_tier"], tier)
            if tier == "none" and int(u["words"]) < MIN_WORDS:
                short[cell] += 1
                continue
            pop[cell] += 1
            firms_in[cell][u["ticker"]] += 1
            item = (order_key(args.seed, u["unit_id"]), u["unit_id"], u["ticker"], u["calendar_year"],
                    u["calendar_quarter"], u["terms"])
            h = heaps[cell]
            if len(h) < 4000:
                heapq.heappush(h, (-int(item[0][:15], 16), item))
            elif -h[0][0] > int(item[0][:15], 16):
                heapq.heapreplace(h, (-int(item[0][:15], 16), item))
    # a cell with few firms cannot fill its share under CELL_FIRM_CAP (the machine-transcript cells: about a dozen
    # firms), so budget against what each cell can actually supply; the rest of the tier's budget moves elsewhere
    capacity = {c: sum(min(n, CELL_FIRM_CAP) for n in fc.values()) for c, fc in firms_in.items()}
    alloc = allocate(args.total, capacity)
    picked = []
    for cell, n in alloc.items():
        firms = collections.Counter()
        for _, item in sorted((-k, it) for k, it in heaps[cell]):
            if len([p for p in picked if p[0] == cell]) >= n:
                break
            if firms[item[2]] >= CELL_FIRM_CAP:
                continue
            firms[item[2]] += 1
            picked.append((cell, item))
    want_ids = {it[1] for _, it in picked}
    neighbours = {}
    for _, it in picked:
        base, i = it[1].rsplit("_", 1)
        neighbours[it[1]] = (f"{base}_{int(i) - 1}", f"{base}_{int(i) + 1}")
    need = want_ids | {x for pair in neighbours.values() for x in pair}
    text = {}
    with gzip.open(SENT, "rt", encoding="utf-8") as f:
        for u in csv.DictReader(f):
            if u["unit_id"] in need:
                text[u["unit_id"]] = u["text"]
    rng = random.Random(args.seed)
    rng.shuffle(picked)
    counts = collections.Counter(c for c, _ in picked)
    # Coders see an opaque id (V0001, ... in shuffled order): the real unit id names the quarter, which would
    # tell a coder whether the sentence is from before or after ChatGPT. The key maps it back (source_unit_id).
    code = {it[1]: f"V{i:04d}" for i, (_, it) in enumerate(picked, 1)}
    with open(OUT / "sample.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["unit_id", "ticker", "previous_unit", "text", "next_unit",
                    "coder1_about_ai", "coder1_tone", "coder1_notes", "coder2_about_ai", "coder2_tone", "coder2_notes"])
        for cell, it in picked:
            prev, nxt = neighbours[it[1]]
            w.writerow([code[it[1]], it[2], text.get(prev, ""), text.get(it[1], ""), text.get(nxt, ""),
                        "", "", "", "", "", ""])
    with open(OUT / "sample_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["unit_id", "source_unit_id", "ticker", "calendar_year", "calendar_quarter", "period", "source_tier",
                    "filter_tier", "matched_terms", "cell_population", "cell_sample", "weight"])
        for cell, it in sorted(picked, key=lambda x: code[x[1][1]]):
            w.writerow([code[it[1]], it[1], it[2], it[3], it[4], cell[0], cell[1], cell[2], it[5], pop[cell],
                        counts[cell], round(pop[cell] / counts[cell], 3)])
    with open(OUT / "strata_population.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period", "source_tier", "filter_tier", "population_units", "sampled",
                    "short_units_excluded_from_none"])
        for p in PERIODS:
            for s in SOURCES:
                for t in TIERS:
                    if pop[(p, s, t)] or short[(p, s, t)]:
                        w.writerow([p, s, t, pop[(p, s, t)], counts[(p, s, t)], short[(p, s, t)]])
    print(f"sampled {len(picked)} units from {sum(pop.values()):,} (seed {args.seed})")
    for t in TIERS:
        print(f"  {t:10s}", {f"{p}/{s}": counts[(p, s, t)] for p in PERIODS for s in SOURCES if pop[(p, s, t)]})
    missing_sources = [s for s in SOURCES if not any(pop[(p, s, t)] for p in PERIODS for t in TIERS)]
    if missing_sources:
        print(f"NOTE: no units from {missing_sources}; rerun after run_measure.py covers them")


if __name__ == "__main__":
    main()
