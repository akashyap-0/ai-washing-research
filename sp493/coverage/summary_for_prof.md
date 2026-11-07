# S&P 493 transcript coverage (ledger as of this commit)

**10,488 of 10,569 eligible company-quarters (99.2%) have a complete transcript; 81 are open.**

The panel is 493 firms × 22 calendar quarters (2021 Q1 to 2026 Q2), which is 10,846 slots. 277 slots are not eligible: 185 pre ipo, 70 not applicable, 22 not yet public.

## Complete transcripts by source

| Source | Transcripts | Share |
|---|---:|---:|
| Motley Fool | 3,661 | 34.9% |
| MarketBeat | 2,515 | 24.0% |
| ROIC | 2,825 | 26.9% |
| Other secondary | 250 | 2.4% |
| Official company text | 1,192 | 11.4% |
| Machine (official audio) | 45 | 0.4% |

Most MarketBeat, ROIC and stockanalysis text traces back to one provider, Quartr. Machine transcripts are reported separately and never counted as verbatim.

## By year

| Year | Eligible | Complete | Open | Motley Fool | MarketBeat | ROIC | Other secondary | Official company text | Machine (official audio) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 1,899 | 1,884 | 15 | 1,522 | 115 | 152 | 22 | 71 | 2 |
| 2022 | 1,905 | 1,890 | 15 | 800 | 415 | 481 | 41 | 142 | 11 |
| 2023 | 1,915 | 1,900 | 15 | 620 | 477 | 545 | 47 | 202 | 9 |
| 2024 | 1,935 | 1,924 | 11 | 710 | 455 | 516 | 40 | 194 | 9 |
| 2025 | 1,943 | 1,927 | 16 | 9 | 702 | 752 | 69 | 388 | 7 |
| 2026 | 972 | 963 | 9 | 0 | 351 | 379 | 31 | 195 | 7 |

**The source mix shifts over time.** Fool supplies most of 2021 and almost nothing after 2024, so any change in measured AI talk around 2025 has to be checked within source tiers.

![Source mix by quarter](figures/source_mix_by_quarter.png)

## The 81 open slots, grouped by reason

**No open transcript found anywhere searched: 51**

ED (22), TROW (8), CRH (7), AES (3), WMB (3), AWK, CEG, ECHO, EXC, NSC, SOLV, TECH, VST

**Official audio exists, not yet transcribed: 15**

VMRK (13), ZBRA (2)

**Partial transcript only (e.g. prepared remarks or Q&A missing): 7**

HSY (2), KHC (2), BSX, ERIE, MCHP

**Only candidate file quarantined (wrong company or rewritten text): 4**

CBOE, CMI, VST, WST

**Needs a human decision: 4**

DOC, GEN, PEG, RVTY

Every open slot, with what was searched and the next step, is in `manual_obtainment_queue.csv` and `transcripts_missing_by_quarter.md`.
