# AI washing in Mag 7 earnings calls

Study of how the seven largest US tech firms (Alphabet, Amazon, Apple, Meta, Microsoft, Nvidia,
Tesla) talk about AI on quarterly earnings calls, calendar Q4 2021 – Q2 2026 (133 expected calls).

The frozen scope, unit of analysis, denominators and what may not be claimed are in
[EARNINGS_CALL_SCOPE.md](EARNINGS_CALL_SCOPE.md). Read that first.

## Layout

| Path | What it is |
|---|---|
| `EARNINGS_CALL_SCOPE.md`, `earnings_call_scope.py` | Frozen scope (Gate 1) and the code that checks it, writes `earnings_calls/coverage_manifest.csv` |
| `earnings_calls/` | Raw transcripts per firm, acquisition log, manifest, teammate passage filter (audit only) |
| `filter_earnings_calls.py`, `earnings_calls_ai_only/` | Primary sentence-level AI filter and its legacy outputs |
| `build_earnings_call_canonical.py`, `earnings_calls_canonical/` | Canonical dataset (sentences, passages, call units) and Gate 4 validation |
| `analysis_calls/`, `figures_calls/` | Exploratory analyses (time series, FinBERT tone, fine-tune, topic network) and figures |
| `ANNOTATION_CODEBOOK.md`, `annotation_prompt.md`, `label_schema.py`, `llm_annotate.py` | Label definitions and LLM annotation tooling, reused for call labeling |
| `METHODS_FACTS.md`, `PROJECT_EXPLAINED_SIMPLE.md` | Verified methods facts; plain-language overview |
| `sp493/` | S&P 493 extension: universe, transcript collection, coverage ledger and audit (`sp493/coverage/`) |
| `export/ai_washing_10-K.csv` | Mag 7 10-K AI sentences, used as a comparison in `analysis_calls/02_finbert_tone.py` |
| `derived/` (git-ignored) | `annotation_complete_labeled.csv`, the SEC-passage labels used to train in `analysis_calls/03_finetune_predict.py` |
| `archive/` | Superseded material: the earlier SEC-filing (8-K vs 10-K) pipeline, its one-off scripts and docs, old status notes and handoff prompts. See `archive/README.md` |

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
