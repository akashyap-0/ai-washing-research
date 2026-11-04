"""Old-vernacular check: did pre-ChatGPT calls talk about AI in words our (2023-era) AI filter does not catch?

Question (Jason, Oct 2026): the AI filter finds AI sentences with today's vocabulary (AI, generative, LLM, machine learning,
...). If 2021-22 calls described the same things as "predictive analytics", "data science", "cognitive", "RPA", ..., the
pre-ChatGPT AI share is understated and part of the post-ChatGPT jump is relabeling. This script measures that.

Data (read-only):
  S&P 493 half 1, Tier A Motley Fool verbatim transcripts (sp493/coverage/half1_call_units.csv -> sp493/earnings_calls/),
    1,276 calls CY Q4 2021 - Q1 2025, one source on both sides of the ChatGPT line. Primary dataset.
  Mag 7: earnings_calls/ + earnings_calls_pre2022_extra/ (17 pre-ChatGPT calls NOT approved by Advik: third-party Fool
    text, an archived PDF, machine captions), restricted to units_comparable_to_sentences == 1
    (earnings_calls_canonical_extended/earnings_call_call_units.csv). Secondary.
Units come from filter_earnings_calls.process_file (every unit, flagged or not), cached in out_vernacular/units_cache.csv.gz.
Pre = calendar quarter <= 2022 Q3, post = >= 2022 Q4 (common.FIRST_POST_QUARTER). "Unflagged" = kind != 'ai'
(so automation / infrastructure borderline units count as unflagged).

Outputs (analysis_calls/out_vernacular/):
  term_trends.csv                 per term x sample: unflagged rate per 1,000 unflagged units pre/post, share of the term's
                                  units that are AI-flagged pre/post, counts, firm-bootstrap CI of the rate ratio, signal
  discovered_terms.csv            pre-ChatGPT words over-represented in core-AI units (Monroe et al. log-odds, informative
                                  Dirichlet prior), top 30 per dataset
  strict_vs_broad.csv             AI share under strict / +SPECIFIC / +SPECIFIC+BROAD definitions, pre vs post, firm bootstrap
  strict_vs_broad_by_section.csv  same, S&P balanced panel, prepared remarks vs Q&A
  quarterly_series.csv            numbers behind fig12
  coder_sheet_old_vernacular.csv  blind human-coding sheet (no matched terms shown)
  coder_sheet_key.csv             unit_id -> stratum, matched terms, sampling weight
figures_calls_extended/fig12_old_vernacular.png

Descriptive only. Keyword hits are not proof a sentence is about AI; the coder sheet is what settles it.
Usage: python analysis_calls/10_old_vernacular.py [--rebuild]   (--rebuild re-parses all transcripts, ~1 min)
"""
import os
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

sys.path.insert(0, common.ROOT)
import filter_earnings_calls as fec  # noqa: E402  read-only use: process_file, CORE_TERMS, WEAK_TERMS

OUTV = os.path.join(common.ROOT, "analysis_calls", "out_vernacular")
FIGX = os.path.join(common.ROOT, "figures_calls_extended")
os.makedirs(OUTV, exist_ok=True)
UNIT_CACHE = os.path.join(OUTV, "units_cache.csv.gz")
POST_Q = common.qkey(*common.FIRST_POST_QUARTER)
SEED = 20261029          # coder-sheet sample and bootstrap
N_BOOT = 1000
SERIES_START, SERIES_END, MIN_CALLS_Q = common.qkey(2021, 4), common.qkey(2024, 4), 20
MAG7_SECTOR = {"alphabet": "Communication Services", "amazon": "Consumer Discretionary", "apple": "Information Technology",
               "meta": "Communication Services", "microsoft": "Information Technology", "nvidia": "Information Technology",
               "tesla": "Consumer Discretionary"}

# ---------------------------------------------------------------------------------------------------------------- terms
# (name, regex). Case-insensitive unless the pattern uses (?-i:...). Started from the brief's lists; refinements made after
# reading pre-ChatGPT hits are marked [added] / [narrowed] (post hoc, so they lean toward finding old-vernacular AI talk).
CLINICAL = (r"decline|impairment|function\w*|disorders?|dysfunction|deficits?|symptoms?|outcomes?|endpoints?|scales?|scores?|"
            r"assessments?|tests?|testing|health|behavio\w+|therapy|performance|abilit\w*|loss|status|benefits?|effects?|"
            r"domains?|measures?")
SPECIFIC = [
    ("predictive analytics", r"\bpredictive analytic(?:s|al)?\b"),
    ("predictive model(s/ing)", r"\bpredictive model(?:s|ing|ling|ers?)?\b"),
    ("predictive maintenance", r"\bpredictive maintenance\b"),
    ("advanced analytics", r"\badvanced analytic(?:s|al)?\b"),
    ("data science / data scientist", r"\bdata scien(?:ce|ces|tists?)\b"),
    ("cognitive (non-clinical) [narrowed]", rf"\bcognitive\b(?!\s+(?:{CLINICAL})\b)"),
    ("intelligent automation/assistant/agent/search/ops", r"\bintelligent\s+(?:process\s+)?(?:automation|assistants?|agents?|"
     r"document processing|search|operations)\b"),
    ("robotic process automation / RPA", r"\brobotic process automation\b|(?-i:\bRPA\b)"),
    ("speech/voice/image/facial/pattern recognition", r"\b(?:speech|voice|image|facial|face|pattern|handwriting|object)\s+recognition\b"),
    ("object detection", r"\bobject detection\b"),
    ("machine vision", r"\bmachine vision\b"),
    ("virtual/digital/voice assistant", r"\b(?:virtual|digital|voice)\s+assistants?\b"),
    ("conversational interface/commerce/platform", r"\bconversational\s+(?:interfaces?|commerce|platforms?|experiences?|"
     r"intelligence|capabilit\w+|banking|agents?|assistants?|bots?|UI)\b"),
    ("self-learning", r"\bself[- ]learning\b"),
    ("learning algorithm(s)", r"\blearning algorithms?\b"),
    ("natural language (not NLP) [added]", r"\bnatural language\b(?!\s+processing)"),
    ("ML (bare, upper case) [added]", r"(?-i:\bML\b)"),
    ("AIOps / MLOps [added]", r"\bAIOps\b|\bMLOps\b"),
    ("recommender system/engine [added]", r"\brecommender\w*"),
    ("anomaly detection [added]", r"\banomaly detection\b"),
    ("digital labor/worker [added]", r"\bdigital (?:labou?r|workers?|workforce)\b"),
    ("named pre-2022 AI brand: Einstein/Watson/Kensho [added]", r"(?-i:\bEinstein\b|(?<!Towers )\bWatson\b|\bKensho\b)"),
]
BROAD = [
    ("analytics", r"\banalytics\b"),
    ("algorithm(s)/algorithmic", r"\balgorithm\w*"),
    ("automation/automate(d)", r"\bautomat\w*"),
    ("big data", r"\bbig data\b"),
    ("digital transformation", r"\bdigital transformations?\b"),
    ("data-driven", r"\bdata[- ]driven\b"),
    ("personalize/personalization", r"\bpersonali[sz](?:e|ed|es|ing|ation|ations)\b"),
    ("bot(s)", r"\bbots?\b"),
    ("predictive (other uses) [added]", r"\bpredictive\b(?!\s+(?:analytic|model|maintenance))"),
    ("intelligent (other uses) [added]", r"\bintelligent\b(?!\s+(?:cloud|edge)\b)"),
]
# Diagnostics only: shown in term_trends.csv, never added to any share (these are what the refinements removed).
EXCLUDED = [
    ("cognitive (clinical: decline, impairment, ...)", rf"\bcognitive\s+(?:{CLINICAL})\b"),
    ("Intelligent Cloud / intelligent edge (segment names)", r"\bintelligent\s+(?:cloud|edge)\b"),
    ("robot/robotic(s) (filter's borderline bucket)", r"\brobot\w*"),
]
TERM_GROUPS = {"SPECIFIC": SPECIFIC, "BROAD": BROAD, "EXCLUDED": EXCLUDED}
TERM_RX = {name: re.compile(rx, re.I) for grp in TERM_GROUPS.values() for name, rx in grp}

EXTRA_STOP = set("""thank thanks think know going want look like just really kind lot sort said say says question questions quarter
quarters year years time ll ve don didn doesn isn re let make get got way see also well yes yeah okay one two three first second
new much million billion percent next call great good right things thing sure people actually little bit mean talk talked
talking""".split())
COMPANY_WORDS = set("""alphabet google youtube meta facebook instagram whatsapp microsoft azure amazon aws apple nvidia tesla
satya nadella sundar pichai mark zuckerberg jensen huang elon musk tim cook andy jassy susan amy hood colette kress""".split())
TOKEN = r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b"
PRIOR_A0 = 1000.0        # total pseudo-count of the informative Dirichlet prior (background = pooled pre-ChatGPT units)
DISC_MIN_AI, DISC_MIN_FIRMS, DISC_TOP = 10, {"sp493": 3, "mag7": 2}, 30


# ---------------------------------------------------------------------------------------------------------------- units
def call_list():
    """One row per call: S&P 493 half 1 (Tier A Fool verbatim) + Mag 7 sentence-comparable calls."""
    sp = pd.read_csv(os.path.join(common.ROOT, "sp493", "coverage", "half1_call_units.csv"))
    assert not sp.file.str.contains("fool_llm").any()
    sp = pd.DataFrame({"dataset": "sp493", "firm": sp.ticker, "ticker": sp.ticker, "sector": sp.gics_sector,
                       "call_id": [Path(f).stem for f in sp.file], "folder": [Path(f).parent.name for f in sp.file],
                       "period_label": sp.period_label, "cal_year": sp.calendar_year, "cal_q": sp.calendar_quarter,
                       "call_date": sp.call_date, "path": [os.path.join(common.ROOT, f) for f in sp.file],
                       "meta_total_units": sp.total_units, "meta_ai_units": sp.ai_units, "unapproved_extra": False,
                       "meta_pre_chatgpt": sp.pre_chatgpt})
    cu = pd.read_csv(os.path.join(common.ROOT, "earnings_calls_canonical_extended", "earnings_call_call_units.csv"))
    cu = cu[cu.units_comparable_to_sentences == 1]
    rows = []
    for r in cu.itertuples():
        main = os.path.join(common.ROOT, "earnings_calls", r.company, r.call_id + ".md")
        extra = os.path.join(common.ROOT, "earnings_calls_pre2022_extra", r.company, r.call_id + ".md")
        path = main if os.path.exists(main) else extra
        assert os.path.exists(path), r.call_id
        rows.append({"dataset": "mag7", "firm": r.company, "ticker": r.ticker, "sector": MAG7_SECTOR[r.company],
                     "call_id": r.call_id, "folder": r.company, "period_label": r.period_label, "cal_year": r.calendar_year,
                     "cal_q": r.calendar_quarter, "call_date": r.call_date, "path": path, "meta_total_units": r.total_units,
                     "meta_ai_units": r.ai_units, "unapproved_extra": path == extra, "meta_pre_chatgpt": np.nan})
    calls = pd.concat([sp, pd.DataFrame(rows)], ignore_index=True)
    calls["q"] = [common.qkey(y, q) for y, q in zip(calls.cal_year, calls.cal_q)]
    calls["post"] = calls.q >= POST_Q
    return calls


def build_units(calls):
    recs = []
    for c in calls.itertuples():
        _, _, rows = fec.process_file(Path(c.path), c.folder)
        for i, r in enumerate(rows):
            recs.append((c.dataset, c.call_id, i, r["section"], r["speaker"], r["text"], r["kind"],
                         "; ".join(r["terms"]), "uncertain" in r["flags"]))
    u = pd.DataFrame(recs, columns=["dataset", "call_id", "unit_idx", "section", "speaker", "text", "kind", "filter_terms",
                                    "uncertain"])
    u["unit_id"] = u.dataset + ":" + u.call_id + ":" + u.unit_idx.map("{:04d}".format)
    return u


def load_units(rebuild=False):
    calls = call_list()
    if rebuild or not os.path.exists(UNIT_CACHE):
        build_units(calls).to_csv(UNIT_CACHE, index=False, compression={"method": "gzip", "mtime": 0})
    u = pd.read_csv(UNIT_CACHE, keep_default_na=False, dtype={"filter_terms": str, "text": str, "speaker": str})
    u["uncertain"] = u.uncertain.astype(str).eq("True")
    u = u.merge(calls.drop(columns=["path", "folder"]), on=["dataset", "call_id"], how="left", validate="many_to_one")
    assert u.firm.notna().all()
    u["unfl"] = u.kind != "ai"
    u["core"] = (u.kind == "ai") & ~u.uncertain
    return calls, u


def strip_core(text):
    for _, rx in fec.CORE_TERMS:
        text = rx.sub(" ", text)
    return text


def add_term_columns(u):
    for name, rx in TERM_RX.items():
        u["t::" + name] = u.text.str.contains(rx, regex=True)
    for g, lst in TERM_GROUPS.items():
        u["g::" + g] = u[["t::" + n for n, _ in lst]].any(axis=1)
    u["spec_unfl"] = u.unfl & u["g::SPECIFIC"]
    u["broad_unfl"] = u.unfl & u["g::BROAD"]
    u["m_core"] = u.core
    u["m_strict"] = ~u.unfl
    u["m_strict_specific"] = u.m_strict | u.spec_unfl
    u["m_strict_specific_broad"] = u.m_strict_specific | u.broad_unfl
    # text used for word discovery / tracking: core AI terms removed from AI units (other units contain none by construction)
    u["disc_text"] = np.where(u.kind == "ai", u.text.map(strip_core), u.text)
    return u


# ---------------------------------------------------------------------------------------------------------------- samples
def samples(calls):
    """name -> boolean mask over calls."""
    out = {}
    sp = calls.dataset == "sp493"
    g = calls[sp].groupby("firm").post.agg(["min", "max"])
    bal = set(g.index[(~g["min"]) & g["max"]])
    out["sp493_balanced"] = sp & calls.firm.isin(bal)
    out["sp493_all"] = sp
    m7 = calls.dataset == "mag7"
    out["mag7_all"] = m7
    out["mag7_to_2024Q4"] = m7 & (calls.q <= SERIES_END)
    appr = m7 & ~calls.unapproved_extra
    g = calls[appr].groupby("firm").post.agg(["min", "max"])
    out["mag7_approved_only_balanced"] = appr & calls.firm.isin(set(g.index[(~g["min"]) & g["max"]]))
    return out


def boot_weights(n_firms, rng):
    """B x F matrix: how many times each firm is drawn in each bootstrap replicate."""
    idx = rng.integers(0, n_firms, size=(N_BOOT, n_firms))
    W = np.zeros((N_BOOT, n_firms))
    for b in range(N_BOOT):
        W[b] = np.bincount(idx[b], minlength=n_firms)
    return W


def ci(a):
    """Percentile 95% CI; undefined (NaN) when more than 2.5% of replicates are not finite (e.g. a zero pre-period rate)."""
    a = np.asarray(a, float)
    if (~np.isfinite(a)).mean() > 0.025:
        return np.nan, np.nan
    a = a[np.isfinite(a)]
    return np.percentile(a, 2.5), np.percentile(a, 97.5)


# ---------------------------------------------------------------------------------------------------------------- 2. strict vs broad
MEASURES = [("core_only", "m_core", "AI units with a core term (weak-only hits dropped)"),
            ("strict", "m_strict", "filter's AI units (core + weak-only)"),
            ("strict_plus_specific", "m_strict_specific", "AI units OR unflagged units with a SPECIFIC term"),
            ("strict_plus_specific_broad", "m_strict_specific_broad", "AI OR SPECIFIC OR BROAD")]


def pre_post_table(cs, measures, rng, extra=None):
    """cs: one row per call with firm, post, n (denominator) and one count column per measure. Call-level shares averaged over
    calls; bootstrap resamples firms."""
    firms = sorted(cs.firm.unique())
    fi = cs.firm.map({f: i for i, f in enumerate(firms)}).values
    W = boot_weights(len(firms), rng)
    rows = []
    for key, col, desc in measures:
        sh = (cs[col] / cs.n).values * 100
        r = {"measure": key, "definition": desc, "n_firms": len(firms)}
        stats = {}
        for per, m in (("pre", ~cs.post.values), ("post", cs.post.values)):
            s_f = np.bincount(fi[m], weights=sh[m], minlength=len(firms))
            n_f = np.bincount(fi[m], minlength=len(firms)).astype(float)
            point = s_f.sum() / n_f.sum()
            bt = (W @ s_f) / (W @ n_f)
            stats[per] = (point, bt)
            r[f"n_calls_{per}"] = int(m.sum())
            r[f"{per}_mean_pct"] = point
            r[f"{per}_ci_lo"], r[f"{per}_ci_hi"] = ci(bt)
            r[f"pooled_units_{per}"] = int(cs.n.values[m].sum())
            r[f"pooled_matched_{per}"] = int(cs[col].values[m].sum())
            r[f"pooled_share_{per}_pct"] = cs[col].values[m].sum() / cs.n.values[m].sum() * 100
        r["diff_pp"] = stats["post"][0] - stats["pre"][0]
        r["diff_ci_lo"], r["diff_ci_hi"] = ci(stats["post"][1] - stats["pre"][1])
        r["ratio"] = stats["post"][0] / stats["pre"][0]
        r["ratio_ci_lo"], r["ratio_ci_hi"] = ci(stats["post"][1] / stats["pre"][1])
        r["pooled_ratio"] = r["pooled_share_post_pct"] / r["pooled_share_pre_pct"]
        if extra:
            r.update(extra)
        rows.append(r)
    return rows


def strict_vs_broad(u, calls, smp):
    cols = [c for _, c, _ in MEASURES]
    per_call = u.groupby(["dataset", "call_id"])[cols].sum().join(u.groupby(["dataset", "call_id"]).size().rename("n"))
    cs_all = calls.set_index(["dataset", "call_id"]).join(per_call).reset_index()
    rng = np.random.default_rng(SEED)
    rows = []
    for name, mask in smp.items():
        for r in pre_post_table(cs_all[mask.values], MEASURES, rng):
            rows.append({"sample": name, **r})
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(OUTV, "strict_vs_broad.csv"), index=False)

    # by section, S&P balanced panel; calls with no detected Q&A (17, e.g. all of Netflix) are dropped
    b = u[u.call_id.isin(calls[smp["sp493_balanced"]].call_id) & (u.dataset == "sp493")]
    ps = b.groupby(["call_id", "section"])[cols].sum().join(b.groupby(["call_id", "section"]).size().rename("n")).reset_index()
    has_both = ps.groupby("call_id").section.nunique().eq(2)
    ps = ps[ps.call_id.isin(has_both.index[has_both])]
    ps = ps.merge(calls[calls.dataset == "sp493"][["call_id", "firm", "post"]], on="call_id")
    rows = []
    for sec in (fec.PREPARED, fec.QA):
        for r in pre_post_table(ps[ps.section == sec], MEASURES, rng, {"section": sec}):
            rows.append({"sample": "sp493_balanced", **r})
    bysec = pd.DataFrame(rows)
    bysec.insert(1, "section", bysec.pop("section"))
    bysec["n_calls_dropped_no_qa"] = int((~has_both).sum())
    bysec.to_csv(os.path.join(OUTV, "strict_vs_broad_by_section.csv"), index=False)
    return out, bysec


# ---------------------------------------------------------------------------------------------------------------- 1c. discovery
def discover(u):
    """Pre-ChatGPT unigrams/bigrams over-represented in core-AI units vs all other units (Monroe, Colaresi & Quinn 2008,
    log-odds with informative Dirichlet prior; counts are units containing the term)."""
    stops = list(ENGLISH_STOP_WORDS | EXTRA_STOP | COMPANY_WORDS)
    weak = [rx for _, rx in fec.WEAK_TERMS]
    core = [rx for _, rx in fec.CORE_TERMS]
    out = []
    for ds in ("sp493", "mag7"):
        d = u[(u.dataset == ds) & ~u.post]
        cv = CountVectorizer(binary=True, ngram_range=(1, 2), min_df=5, stop_words=stops, token_pattern=TOKEN)
        X = cv.fit_transform(d.disc_text)
        w = np.array(cv.get_feature_names_out())
        g = d.core.values
        yi = np.asarray(X[g].sum(0)).ravel().astype(float)
        yj = np.asarray(X[~g].sum(0)).ravel().astype(float)
        ni, nj = yi.sum(), yj.sum()
        a = PRIOR_A0 * (yi + yj) / (yi + yj).sum()
        delta = np.log((yi + a) / (ni + PRIOR_A0 - yi - a)) - np.log((yj + a) / (nj + PRIOR_A0 - yj - a))
        z = delta / np.sqrt(1 / (yi + a) + 1 / (yj + a))
        Xg = X[g].tocsc()
        firm_codes = pd.factorize(d.firm.values[g])[0]
        res = pd.DataFrame({"term": w, "n_core_ai_units": yi.astype(int), "n_other_units": yj.astype(int),
                            "log_odds": delta, "z": z})
        res["n_firms_in_ai_units"] = [len(set(firm_codes[Xg.indices[Xg.indptr[k]:Xg.indptr[k + 1]]])) for k in range(len(w))]
        res["in_filter"] = ["weak" if any(rx.search(t) for rx in weak) else "core" if any(rx.search(t) for rx in core) else ""
                            for t in res.term]
        keep = (res.n_core_ai_units >= DISC_MIN_AI) & (res.n_firms_in_ai_units >= DISC_MIN_FIRMS[ds]) & (res.in_filter == "")
        top = res[keep].sort_values("z", ascending=False).head(DISC_TOP).copy()
        top["rank"] = range(1, len(top) + 1)
        top["core_ai_units_total"], top["other_units_total"] = int(g.sum()), int((~g).sum())
        top["rate_core_ai_per1000"] = top.n_core_ai_units / g.sum() * 1000
        top["rate_other_per1000"] = top.n_other_units / (~g).sum() * 1000
        top["in_term_lists"] = [", ".join(n for n, rx in TERM_RX.items() if rx.search(t)) for t in top.term]
        top.insert(0, "dataset", ds)
        out.append(top)
    disc = pd.concat(out, ignore_index=True)
    disc = disc[["dataset", "rank", "term", "n_core_ai_units", "n_other_units", "n_firms_in_ai_units", "rate_core_ai_per1000",
                 "rate_other_per1000", "log_odds", "z", "core_ai_units_total", "other_units_total", "in_term_lists"]]
    disc.to_csv(os.path.join(OUTV, "discovered_terms.csv"), index=False)
    return disc


def add_discovered_columns(u, disc):
    vocab = sorted(set(disc.term))
    cv = CountVectorizer(binary=True, ngram_range=(1, 2), stop_words=list(ENGLISH_STOP_WORDS | EXTRA_STOP | COMPANY_WORDS),
                         token_pattern=TOKEN, vocabulary=vocab)
    X = cv.transform(u.disc_text)
    cols = pd.DataFrame((X > 0).toarray(), columns=["d::" + t for t in cv.get_feature_names_out()], index=u.index)
    return pd.concat([u, cols], axis=1)


# ---------------------------------------------------------------------------------------------------------------- 1. term trends
SIG_MIN, SIG_FALL, SIG_RISE, SIG_EXCESS_PP = 10, 0.8, 1.25, 5.0


def signal(r):
    """Rule (thresholds fixed before looking at results): needs >= 10 unflagged units pre and >= 10 units post.
    'AI co-mention rises' = the share of the term's units that are AI-flagged rises by >= 5 pp MORE than the share of all
    units that are AI-flagged (every word co-occurs with AI more after ChatGPT simply because AI talk grew)."""
    if r.n_unflagged_pre < SIG_MIN or r.n_units_post < SIG_MIN:
        return "too rare"
    ratio, up = r.rate_ratio_post_pre, r.excess_ai_share_change_pp >= SIG_EXCESS_PP
    if ratio < SIG_FALL:
        return "SUBSTITUTION: unflagged use falls, AI co-mention rises" if up else "falling, no extra AI co-mention"
    if ratio > SIG_RISE:
        return "rising unflagged use" + (" (AI co-mention rises too)" if up else "")
    return "flat" + (" (AI co-mention rises)" if up else "")


def term_trends(u, calls, smp, disc):
    terms = [("GROUP TOTAL", f"any {g} term", f"union of the {g} regexes", "g::" + g) for g in ("SPECIFIC", "BROAD")]
    terms += [(g, n, TERM_RX[n].pattern, "t::" + n) for g, lst in TERM_GROUPS.items() for n, _ in lst]
    dsrc = disc.groupby("term").dataset.agg(lambda s: "+".join(sorted(set(s))))
    terms += [(f"DISCOVERED ({dsrc[t]})", t, "token/bigram after stop-word removal: " + TOKEN, "d::" + t) for t in sorted(dsrc.index)]
    tcols = [c for *_, c in terms]
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for name in ("sp493_balanced", "sp493_all", "mag7_all"):
        d = u[u.call_id.isin(calls[smp[name]].call_id) & u.dataset.eq("sp493" if name.startswith("sp") else "mag7")]
        firms = sorted(d.firm.unique())
        fidx = d.firm.map({f: i for i, f in enumerate(firms)}).values
        W = boot_weights(len(firms), rng)
        T = d[tcols].values
        res = {}
        for per, m in (("pre", ~d.post.values), ("post", d.post.values)):
            unf = d.unfl.values & m
            ai = (~d.unfl.values) & m
            res[per] = dict(
                n_units=T[m].sum(0), n_unfl=T[unf].sum(0), n_ai=T[ai].sum(0), denom=unf.sum(), total=m.sum(),
                n_firms=np.array([len(set(fidx[unf & T[:, k]])) for k in range(T.shape[1])]),
                F_num=np.vstack([np.bincount(fidx[unf & T[:, k]], minlength=len(firms)) for k in range(T.shape[1])]).T,
                F_den=np.bincount(fidx[unf], minlength=len(firms)).astype(float))
        bt = {per: (W @ res[per]["F_num"]) / (W @ res[per]["F_den"])[:, None] for per in res}
        with np.errstate(divide="ignore", invalid="ignore"):
            br = bt["post"] / bt["pre"]
        for k, (grp, tname, rx, _) in enumerate(terms):
            pre, post = res["pre"], res["post"]
            rp, rq = pre["n_unfl"][k] / pre["denom"] * 1000, post["n_unfl"][k] / post["denom"] * 1000
            lo, hi = ci(br[:, k])
            rows.append({
                "sample": name, "group": grp, "term": tname, "regex_or_rule": rx,
                "n_units_pre": int(pre["n_units"][k]), "n_units_post": int(post["n_units"][k]),
                "n_unflagged_pre": int(pre["n_unfl"][k]), "n_unflagged_post": int(post["n_unfl"][k]),
                "n_firms_unflagged_pre": int(pre["n_firms"][k]), "n_firms_unflagged_post": int(post["n_firms"][k]),
                "unflagged_units_pre": int(pre["denom"]), "unflagged_units_post": int(post["denom"]),
                "rate_unfl_pre_per1000": rp, "rate_unfl_post_per1000": rq,
                "rate_ratio_post_pre": rq / rp if rp > 0 else np.nan, "rate_ratio_ci_lo": lo, "rate_ratio_ci_hi": hi,
                "n_in_ai_units_pre": int(pre["n_ai"][k]), "n_in_ai_units_post": int(post["n_ai"][k]),
                "ai_share_pre_pct": pre["n_ai"][k] / pre["n_units"][k] * 100 if pre["n_units"][k] else np.nan,
                "ai_share_post_pct": post["n_ai"][k] / post["n_units"][k] * 100 if post["n_units"][k] else np.nan,
                "baseline_ai_share_all_units_pre_pct": (pre["total"] - pre["denom"]) / pre["total"] * 100,
                "baseline_ai_share_all_units_post_pct": (post["total"] - post["denom"]) / post["total"] * 100})
    tt = pd.DataFrame(rows)
    tt["ai_share_change_pp"] = tt.ai_share_post_pct - tt.ai_share_pre_pct
    tt["excess_ai_share_change_pp"] = tt.ai_share_change_pp - (tt.baseline_ai_share_all_units_post_pct
                                                                - tt.baseline_ai_share_all_units_pre_pct)
    tt["signal"] = tt.apply(signal, axis=1)
    tt["rate_ratio_ci_excludes_1"] = (tt.rate_ratio_ci_hi < 1) | (tt.rate_ratio_ci_lo > 1)
    tt.to_csv(os.path.join(OUTV, "term_trends.csv"), index=False)
    return tt


# ---------------------------------------------------------------------------------------------------------------- 4. figure
def quarterly(u, calls, smp):
    d = u[u.call_id.isin(calls[smp["sp493_balanced"]].call_id) & (u.dataset == "sp493")]
    pc = d.groupby("call_id").agg(n=("text", "size"), ai=("m_strict", "sum"), core=("m_core", "sum"), unfl=("unfl", "sum"),
                                  spec=("spec_unfl", "sum"), broad=("broad_unfl", "sum"))
    pc = pc.join(calls[calls.dataset == "sp493"].set_index("call_id")[["q", "firm"]])
    pc["strict_pct"] = pc.ai / pc.n * 100
    pc["core_pct"] = pc.core / pc.n * 100
    pc["specific_per1000_unfl"] = pc.spec / pc.unfl * 1000
    pc["broad_pct_unfl"] = pc.broad / pc.unfl * 100
    rows = []
    for q, g in pc.groupby("q"):
        r = {"quarter": f"{int(q)}Q{int(round((q % 1) * 4)) + 1}", "q": q, "n_calls": len(g), "units": int(g.n.sum()),
             "unflagged_units": int(g.unfl.sum()), "ai_units": int(g.ai.sum()), "specific_unflagged_units": int(g.spec.sum()),
             "broad_unflagged_units": int(g.broad.sum())}
        for c in ("strict_pct", "core_pct", "specific_per1000_unfl", "broad_pct_unfl"):
            r[c] = g[c].mean()
            r[c + "_ci95"] = 1.96 * g[c].std(ddof=1) / np.sqrt(len(g))   # one call per firm per quarter
        rows.append(r)
    qs = pd.DataFrame(rows)
    qs["in_figure"] = (qs.q >= SERIES_START) & (qs.q <= SERIES_END) & (qs.n_calls >= MIN_CALLS_Q)
    qs.to_csv(os.path.join(OUTV, "quarterly_series.csv"), index=False)
    return qs


def fig12(qs, svb, n_firms):
    INK, LAUNCH, GRID = "#222222", "#B22222", "#e6e6e6"
    C_STRICT, C_BROAD, C_SPEC = INK, "#E69F00", "#0072B2"
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#888888"})
    q = qs[qs.in_figure].sort_values("q")
    lx = POST_Q - 0.125
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.9), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    ends = []
    for col, color, lab in [("strict_pct", C_STRICT, "AI sentences (filter, strict)\n% of all sentences"),
                            ("broad_pct_unfl", C_BROAD, "BROAD old words (analytics, automation,\n"
                             "digital transformation, ...)\n% of unflagged sentences"),
                            ("specific_per1000_unfl", C_SPEC, "SPECIFIC old AI words\n% of unflagged sentences")]:
        y = q[col] / (10 if col.startswith("specific") else 1)
        e = q[col + "_ci95"] / (10 if col.startswith("specific") else 1)
        ax.fill_between(q.q, y - e, y + e, color=color, alpha=0.12, lw=0)
        ax.plot(q.q, y, color=color, lw=3 if col == "strict_pct" else 2.4, marker="o", ms=5)
        ends.append([y.iloc[-1], lab, color])
    ends.sort()
    for i in range(1, len(ends)):  # keep direct labels from overlapping
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 0.42)
    for yy, lab, color in ends:
        ax.text(q.q.iloc[-1] + 0.08, yy, lab, color=color, fontsize=9.5, fontweight="bold", va="center")
    ax.axvline(lx, color=LAUNCH, lw=2)
    ax.text(lx + 0.04, ax.get_ylim()[1] * 0.97, "ChatGPT release\n30 Nov 2022", color=LAUNCH, fontsize=10, fontweight="bold", va="top")
    ax.set_xlim(q.q.min() - 0.15, q.q.max() + 1.25)
    ax.set_ylabel("% of sentences (call average, 95% CI band)", fontsize=10.5)
    ax.set_title("A. Strict AI talk vs older vocabulary (same scale)", fontsize=12, fontweight="bold", loc="left")
    ax.grid(axis="y", color=GRID)

    ax = axes[1]
    y, e = q.specific_per1000_unfl, q.specific_per1000_unfl_ci95
    ax.fill_between(q.q, (y - e).clip(lower=0), y + e, color=C_SPEC, alpha=0.15, lw=0)
    ax.plot(q.q, y, color=C_SPEC, lw=2.6, marker="o", ms=5)
    for xx, yy, n in zip(q.q, y, q.specific_unflagged_units):
        ax.text(xx, yy + 0.03, str(n), fontsize=8, ha="center", va="bottom", color="#555555")
    for per, m in (("before", q.q < POST_Q), ("after", q.q >= POST_Q)):
        mean = np.average(q.specific_per1000_unfl[m], weights=q.n_calls[m])
        x0, x1 = q.q[m].min(), q.q[m].max()
        ax.plot([x0, x1], [mean, mean], color=C_SPEC, lw=1.4, ls="--", alpha=0.8)
        ax.text(x1, mean - 0.02, f"{per}: {mean:.2f}", color=C_SPEC, fontsize=9, ha="right", va="top", fontweight="bold")
    ax.axvline(lx, color=LAUNCH, lw=2)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("SPECIFIC old AI words per 1,000 unflagged sentences", fontsize=10.5)
    ax.set_title("B. Zoom: SPECIFIC old AI words only (numbers = sentences)", fontsize=12, fontweight="bold", loc="left")
    ax.grid(axis="y", color=GRID)
    for a in axes:
        a.set_xticks(q.q.values[::2]); a.set_xticklabels(q.quarter.values[::2], fontsize=9, rotation=45)
        a.set_xlabel("Calendar quarter reported", fontsize=10)

    s = svb[svb["sample"] == "sp493_balanced"].set_index("measure")
    st, sp_, br = s.loc["strict"], s.loc["strict_plus_specific"], s.loc["strict_plus_specific_broad"]
    fig.suptitle(f"S&P 493 (half 1, balanced panel of {n_firms} firms): before ChatGPT, old AI vocabulary adds little to AI talk",
                 fontsize=15.5, fontweight="bold", x=0.02, ha="left", y=0.99)
    fig.text(0.02, 0.915, f"AI share of call sentences before vs after: strict {st.pre_mean_pct:.2f}% vs {st.post_mean_pct:.2f}%;  "
             f"+ SPECIFIC old AI words {sp_.pre_mean_pct:.2f}% vs {sp_.post_mean_pct:.2f}%;  + BROAD words too "
             f"{br.pre_mean_pct:.2f}% vs {br.post_mean_pct:.2f}%.\nKeyword hits only: the human coder sheet decides whether "
             "these sentences are really about AI.", fontsize=10.5, color="#444444", va="top")
    fig.text(0.02, 0.012, "One source (Motley Fool verbatim transcripts) on both sides of the line. 'Unflagged' = sentences the AI filter did not "
             "flag (includes its automation/infrastructure borderline buckets).\nSPECIFIC = predictive analytics/models, advanced analytics, "
             "data science, cognitive (non-clinical), RPA, speech/image recognition, virtual assistants, ML, AIOps, Einstein/Watson/Kensho, ...\n"
             "BROAD = analytics, automation, digital transformation, data-driven, personalization, bots, ...  All regexes: "
             f"analysis_calls/out_vernacular/term_trends.csv. Quarters with fewer than {MIN_CALLS_Q} calls dropped.",
             fontsize=8.6, color="#555555")
    fig.tight_layout(rect=(0, 0.075, 1, 0.86))
    fig.savefig(os.path.join(FIGX, "fig12_old_vernacular.png"), dpi=160)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------------- 3. coder sheet
TARGETS = {("pre", "sp493", "SPECIFIC"): 110, ("pre", "sp493", "BROAD"): 90, ("pre", "mag7", "SPECIFIC"): 25,
           ("pre", "mag7", "BROAD"): 25, ("post", "sp493", "SPECIFIC"): 40, ("post", "sp493", "BROAD"): 40,
           ("post", "mag7", "SPECIFIC"): 10, ("post", "mag7", "BROAD"): 10,
           ("pre", "sp493", "NO_TERM"): 40, ("pre", "mag7", "NO_TERM"): 10}
NO_TERM_MIN_WORDS = 8


def equal_allocation(sizes, total):
    """Split `total` as evenly as possible over cells, never above a cell's size (water-filling)."""
    alloc = {k: 0 for k in sizes}
    left, open_ = total, [k for k in sizes if sizes[k] > 0]
    while left > 0 and open_:
        share = max(left // len(open_), 1)
        for k in sorted(open_, key=lambda k: (sizes[k], k)):
            if left == 0:
                break
            add = min(share, sizes[k] - alloc[k], left)
            alloc[k] += add
            left -= add
        open_ = [k for k in open_ if alloc[k] < sizes[k]]
    return alloc


def systematic(df, n, rng, sort_cols):
    """Equal-probability systematic sample from a list sorted by sector/firm (implicit stratification), random start."""
    if n >= len(df):
        return df
    df = df.assign(_r=rng.random(len(df))).sort_values(sort_cols + ["_r"])
    step = len(df) / n
    pos = (rng.random() * step + step * np.arange(n)).astype(int)
    return df.iloc[pos]


def coder_sheet(u, calls):
    rng = np.random.default_rng(SEED)
    spec_names = [n for n, _ in SPECIFIC]
    broad_names = [n for n, _ in BROAD]
    names = np.array(spec_names + broad_names)
    pool = u[u.unfl].copy()
    pool["period"] = np.where(pool.post, "post", "pre")
    pool["group"] = np.where(pool["g::SPECIFIC"], "SPECIFIC", np.where(pool["g::BROAD"], "BROAD", "NO_TERM"))
    pool["matched_terms"] = [" | ".join(names[r]) for r in pool[["t::" + n for n in names]].values]
    nt = pool.group.eq("NO_TERM")
    pool = pool[~nt | ((pool.text.str.split().str.len() >= NO_TERM_MIN_WORDS) & (pool.speaker != "Operator") & ~pool.post)]
    cells = {k: pool[(pool.period == k[0]) & (pool.dataset == k[1]) & (pool.group == k[2])] for k in TARGETS}

    # final allocation before any sampling: a Mag 7 shortfall moves to S&P (same period/group); an S&P shortfall to the
    # other term group of the same period
    target = dict(TARGETS)
    for (per, ds, grp), t in TARGETS.items():
        if ds == "mag7" and len(cells[(per, ds, grp)]) < t and grp != "NO_TERM":
            target[(per, ds, grp)] = len(cells[(per, ds, grp)])
            target[(per, "sp493", grp)] += t - len(cells[(per, ds, grp)])
    for per in ("pre", "post"):
        for grp, other in (("SPECIFIC", "BROAD"), ("BROAD", "SPECIFIC")):
            k = (per, "sp493", grp)
            if len(cells[k]) < target[k]:
                target[(per, "sp493", other)] += target[k] - len(cells[k])
                target[k] = len(cells[k])
    picks = []
    for (per, ds, grp), t in target.items():
        cell = cells[(per, ds, grp)].copy()
        sort_cols = ["sector", "firm"] if ds == "sp493" else ["firm"]
        if grp == "NO_TERM":
            pick = systematic(cell, t, rng, sort_cols)
            picks.append(pick.assign(primary_term="(none)", stratum=f"{per}|{ds}|{grp}", stratum_N=len(cell), stratum_n=len(pick)))
            continue
        names_g = spec_names if grp == "SPECIFIC" else broad_names
        freq = {n: int(cell["t::" + n].sum()) for n in names_g}
        # primary term = rarest matched term of the group in this cell, so rare terms get their own stratum
        tm = cell[["t::" + n for n in names_g]].values
        cell["primary_term"] = [min((n for n, hit in zip(names_g, r) if hit), key=lambda n: (freq[n], n)) for r in tm]
        alloc = equal_allocation(cell.primary_term.value_counts().to_dict(), t)
        for term in sorted(alloc):
            if alloc[term]:
                sub = cell[cell.primary_term == term]
                pick = systematic(sub, alloc[term], rng, sort_cols)
                picks.append(pick.assign(stratum=f"{per}|{ds}|{grp}|{term}", stratum_N=len(sub), stratum_n=len(pick)))
    s = pd.concat(picks, ignore_index=True)
    assert not s.unit_id.duplicated().any()
    s["weight"] = s.stratum_N / s.stratum_n

    # context: previous / next unit in the same call
    key = u.set_index("unit_id").text
    s["previous_unit"] = [key.get(f"{d}:{c}:{i - 1:04d}", "") for d, c, i in zip(s.dataset, s.call_id, s.unit_idx)]
    s["next_unit"] = [key.get(f"{d}:{c}:{i + 1:04d}", "") for d, c, i in zip(s.dataset, s.call_id, s.unit_idx)]
    s["calendar_quarter"] = [f"{y}Q{q}" for y, q in zip(s.cal_year, s.cal_q)]
    s = s.sample(frac=1, random_state=SEED).reset_index(drop=True)
    sheet = s[["unit_id", "dataset", "ticker", "period_label", "calendar_quarter", "section", "previous_unit", "text", "next_unit"]].copy()
    sheet["coder_id"] = ""
    sheet["q_is_about_ai"] = ""
    sheet["notes"] = ""
    sheet.to_csv(os.path.join(OUTV, "coder_sheet_old_vernacular.csv"), index=False)
    keyf = s[["unit_id", "dataset", "firm", "ticker", "sector", "period", "calendar_quarter", "group", "primary_term", "matched_terms",
              "kind", "stratum", "stratum_N", "stratum_n", "weight", "unapproved_extra"]].rename(
        columns={"unapproved_extra": "mag7_unapproved_pre2022_extra_source", "kind": "filter_kind"})
    keyf.to_csv(os.path.join(OUTV, "coder_sheet_key.csv"), index=False)
    return keyf


# ---------------------------------------------------------------------------------------------------------------- main
def main():
    calls, u = load_units(rebuild="--rebuild" in sys.argv)
    chk = calls.set_index(["dataset", "call_id"]).join(u.groupby(["dataset", "call_id"]).size().rename("n"))
    off = chk[chk.n != chk.meta_total_units]
    print(f"calls {len(calls)} units {len(u)}; calls whose unit count differs from metadata: "
          f"{len(off)} ({', '.join(off.index.get_level_values(1)[:12])})")
    mism = calls[(calls.dataset == "sp493") & (calls.meta_pre_chatgpt.astype(str) == "False") & ~calls.post]
    print(f"S&P calls reporting CY<=2022Q3 but marked pre_chatgpt=False (held on/after 30 Nov 2022), counted as PRE here: "
          f"{', '.join(mism.call_id)}")
    u = add_term_columns(u)
    smp = samples(calls)
    for k, m in smp.items():
        c = calls[m]
        print(f"  sample {k}: {c.firm.nunique()} firms, {(~c.post).sum()} pre calls, {c.post.sum()} post calls")

    svb, bysec = strict_vs_broad(u, calls, smp)
    show = ["sample", "measure", "n_calls_pre", "n_calls_post", "pre_mean_pct", "pre_ci_lo", "pre_ci_hi", "post_mean_pct",
            "post_ci_lo", "post_ci_hi", "diff_pp", "diff_ci_lo", "diff_ci_hi", "ratio", "ratio_ci_lo", "ratio_ci_hi", "pooled_ratio"]
    print("\nSTRICT VS BROAD\n" + svb[show].round(3).to_string(index=False))
    print("\nBY SECTION (S&P balanced)\n" + bysec[["section"] + show[1:]].round(3).to_string(index=False))

    disc = discover(u)
    print("\nDISCOVERED\n" + disc[["dataset", "rank", "term", "n_core_ai_units", "n_other_units", "n_firms_in_ai_units", "z"]]
          .round(2).to_string(index=False))
    u = add_discovered_columns(u, disc)
    tt = term_trends(u, calls, smp, disc)
    show = ["group", "term", "n_units_pre", "n_units_post", "n_unflagged_pre", "n_unflagged_post", "rate_unfl_pre_per1000",
            "rate_unfl_post_per1000", "rate_ratio_post_pre", "rate_ratio_ci_lo", "rate_ratio_ci_hi", "ai_share_pre_pct",
            "ai_share_post_pct", "signal"]
    for name in ("sp493_balanced", "mag7_all"):
        print(f"\nTERM TRENDS {name}\n" + tt[tt["sample"] == name][show].round(2).to_string(index=False))

    qs = quarterly(u, calls, smp)
    print("\nQUARTERLY (S&P balanced)\n" + qs.round(3).to_string(index=False))
    fig12(qs, svb, calls[smp["sp493_balanced"]].firm.nunique())

    keyf = coder_sheet(u, calls)
    print("\nCODER SHEET\n" + keyf.groupby(["period", "dataset", "group"]).size().to_string())
    print(keyf.groupby(["group", "primary_term"]).size().to_string())
    print(keyf.sector.value_counts().to_string())


if __name__ == "__main__":
    main()
