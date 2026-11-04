# Is pre-ChatGPT AI talk hidden in older vocabulary?

Prof. Schloetzer asked, 2026-10-28, whether language before ChatGPT isn't AI language, or whether
it is AI language in a different vernacular. Our filter finds AI sentences with today's
vocabulary. If firms in 2021-22 described AI in other words, the "before" share is too low and
the jump after ChatGPT is partly relabeling. Script: `analysis_calls/10_old_vernacular.py`.

## Short answer

**Keyword evidence says older vocabulary adds little and does not explain the jump.** That is
true in both datasets.

- In the S&P 493 half-1 data, 474 pre-ChatGPT calls contain 93 unflagged sentences with specific
  older AI terms. For comparison, the filter already flags 1,879 sentences in the same calls.
  The 93 sentences come from 28 firms, and S&P Global (Kensho) and IBM (Watson, AIOps) account
  for 37 of them.
- **The older terms did not fade after ChatGPT.** Their rate in unflagged sentences rose, from
  0.37 to 0.51 per 1,000 units, which is the opposite of what relabeling predicts.
- **These are keyword hits, not judgements.** The coder sheet below is what settles whether these
  sentences are about AI.

## Does the jump survive a broader definition?

S&P 493 half 1, balanced panel of 93 firms with Tier A calls on both sides (353 calls before,
778 after). Values are the AI share of call sentences, as the call average, with 95% confidence
intervals from resampling firms.

| Definition | Before | After | After ÷ before |
|---|---|---|---|
| Strict: the filter's AI sentences | 0.78% [0.60, 1.00] | 2.13% [1.54, 2.76] | 2.72 [2.05, 3.49] |
| Strict + specific older AI terms | 0.82% | 2.18% | 2.66 [2.00, 3.40] |
| Strict + specific + broad terms | 1.23% | 2.55% | 2.07 [1.64, 2.55] |
| Core terms only (no weak hits) | 0.17% | 1.37% | 8.1 [4.9, 14.1] |

- **The absolute jump stays about 1.3 percentage points under every definition.**
- **Prepared remarks and Q&A look the same.**
- **Mag 7, for comparison** (6 firms, 23 calls before and 83 after): strict 6.05% → 20.79%, ratio
  3.4; strict + broad 6.95% → 21.24%, ratio 3.1. Twelve of the 23 "before" calls are from sources
  not yet approved (`earnings_calls_pre2022_extra/`). With approved sources only (3 firms), the
  strict share goes from 3.97% to 22.26%.

The term groups are:

- **Specific:** predictive analytics and models, advanced analytics, data science, cognitive
  (non-clinical), intelligent automation and assistants, RPA, speech, image and pattern
  recognition, virtual assistants, bare "ML", AIOps, and Einstein, Watson and Kensho.
- **Broad:** analytics, automation, digital transformation, data-driven, big data,
  personalization, bots.

Every regex is listed in `term_trends.csv`.

## Words that did fade after ChatGPT

- **In the S&P data**, the clearest declines are "digital transformation" (rate ratio 0.46
  [0.24, 0.82]), cloud, edge, hybrid (mostly IBM), and cognitive.
- **In the Mag 7**, the clearest are automation, digital, engine and personalization.

These look like 2021 buzzwords that AI replaced in the talking points, not other names for AI.
The per-term counts are small (often under 20 sentences), so each trend on its own is noisy.

## Caveats

- **Weak hits drive the S&P "before" share.** 78% of pre-ChatGPT S&P AI sentences are weak-only
  hits, mostly a bare "model". With core terms only, the jump is about 8× rather than 2.7×. So
  outside tech, the filter's weak terms may *overstate* pre-ChatGPT AI talk.
- **The filter misses a named product.** After ChatGPT it misses Salesforce "Einstein" (57
  sentences), which is not in its product list.
- **Six calls held between 30 Nov and 8 Dec 2022 report CY 2022 Q3** and are counted as
  "before".
- **2023 Q1 is thin**, with only 55 calls, because of a Fool coverage gap.
- **The filter is not validated.** These results are descriptive only.

## Human check (coder sheet)

`coder_sheet_old_vernacular.csv` has 400 sentences, each with the sentence before and after it:

| Group | Sentences |
|---|---|
| Before ChatGPT, contains an older term | 250 (104 specific, 146 broad) |
| Before ChatGPT, contains no candidate term | 50 (to see what the word list misses entirely) |
| After ChatGPT, contains an older term | 100 |

Coders answer `q_is_about_ai` (1 / 0 / unclear). The term that matched is hidden from them and
kept in `coder_sheet_key.csv`.

## Files

| File | Contents |
|---|---|
| `term_trends.csv` | Per term: rates and counts before and after |
| `discovered_terms.csv` | Words that surrounded AI talk in 2021-22, found by log-odds |
| `strict_vs_broad.csv`, `strict_vs_broad_by_section.csv` | The definition comparison above |
| `quarterly_series.csv` | Quarter-by-quarter values behind the figure |
| `coder_sheet_old_vernacular.csv`, `coder_sheet_key.csv` | The human check |
| `units_cache.csv.gz` | Every sentence with its filter verdict; 32 MB, regenerable |
| `figures_calls_extended/fig12_old_vernacular.png` | The figure |
