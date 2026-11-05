"""Recovery phase 1 (2026-11-04): clear the known recoverable defects found by the reconciliation.

  BDX FY25 Q1      re-fetched from the MarketBeat URL in its log (the saved file was a Boston Scientific call)
  AMGN x3          re-fetched from the logged MarketBeat URLs (saved files were empty / a 309-word fragment)
  CPRT FY26 Q4     the ROIC page itself contains an agent tool-call line ('default_api:view_file ... audio.mp3'), so
                   ROIC's text looks agent-generated from audio; replaced by the MarketBeat/Quartr transcript
  MCHP FY23 Q2     MarketBeat's own text starts mid-CFO remarks and ROIC's free page shows only operator turns:
                   decided partial_only
  BEN/JCI/PH       three Fool 2021 pages that were never written because a page with the same (mislabelled) Fool
                   fiscal label already had the filename; rebuilt from the cached page with sp493_pull.py's own
                   parser and header, under a filename carrying the corrected fiscal label and the call date
  AMCR x2          the two files linked by reconcile_results.py are logged here as well
Writes new raw files only (never overwrites), updates results/*.json with history, appends recovery_log.csv.
Usage: python sp493/full_coverage/recover_phase1.py
"""
import csv
import gzip
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import fetch_tools as ft  # noqa: E402
import sp493_pull as P  # noqa: E402

ROOT = ft.ROOT
PH = "recovery-1"
TODAY = "2026-11-04"
U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
MB_PUB = "MarketBeat (transcript provided by Quartr)"
MB_TEXT = "verbatim (speaker-labelled, timestamped transcript as published; produced by Quartr, not company-official)"
MB_LIM = ("Body is the page's transcript section only (speaker, title, timestamp, paragraphs; HTML entities decoded); "
          "the page's AI-generated Key Takeaways and other page text excluded; wording unmodified. "
          "Raw page bytes kept under cache/sp493_sources/pages/.")


def marketbeat(tk, y, q, fiscal, fiscal_hdr, url, dest, reason, names):
    status, page, _ = ft.cached_get(url)
    d = ft.extract_marketbeat(page) if status == 200 else None
    if not d or not d["turns"]:
        ft.log_attempt(PH, tk, y, q, "fetch MarketBeat", url, status, "no transcript", "", reason)
        return False
    body = ft.render_marketbeat(d["turns"])
    qc = ft.quality(body, names)
    if not (qc["ok"] and qc["named"] and qc["qa"] and qc["opening"]):
        ft.log_attempt(PH, tk, y, q, "fetch MarketBeat", url, status, "failed checks", "", f"{qc}")
        return False
    u = U[tk]
    meta = {"Company": u["security"], "Ticker": tk, "CIK": u["cik"], "Fiscal period reported": fiscal_hdr,
            "Calendar quarter assigned": f"{y} Q{q}",
            "Call date": f"{d['date_text']} (date shown on the MarketBeat page)", "IPO date": "before 2021",
            "Source tier": "secondary_verbatim", "Source publisher": MB_PUB, "Source URL": url,
            "Retrieval date": ft.cache_meta(url).get("retrieved", TODAY)[:10], "Text type": MB_TEXT,
            "Limitation": MB_LIM + f" Page title: '{d['title']}'."}
    if not (ROOT / dest).exists():
        ft.write_new(dest, meta, body)
    ft.log_attempt(PH, tk, y, q, "fetch MarketBeat", url, status, "new_complete", dest,
                   f"{qc['words']} words, {len(d['turns'])} turns; {reason}")
    ft.update_result(tk, y, q, reason, PH, outcome="new_complete", transcript_quality="secondary_verbatim", file=dest,
                     source_publisher=MB_PUB, source_url=url, fiscal_period_label=fiscal,
                     add_searches=[f"{TODAY} re-fetch {url}: full Quartr transcript ({qc['words']} words, "
                                   f"{len(d['turns'])} turns, page title '{d['title']}')"])
    return True


raw = "sp493/full_coverage/raw/secondary_verbatim"
done = []
done.append(marketbeat("BDX", 2024, 4, "FY25_Q1", "FY25 Q1 (fiscal year ends Sep 30)",
                       "https://www.marketbeat.com/earnings/reports/2025-2-5-becton-dickinson-and-company-stock/",
                       f"{raw}/bdx/BDX_FY25_Q1_secondary_verbatim.md",
                       "earlier file (Boston Scientific text) is quarantined; page re-fetched and checked: BD named, "
                       "first quarter fiscal 2025, prepared remarks and Q&A", ["becton", "bd's", "bd "]))
for y, q, url in [(2025, 1, "https://www.marketbeat.com/earnings/reports/2025-5-1-amgen-inc-stock/"),
                  (2025, 3, "https://www.marketbeat.com/earnings/reports/2025-11-4-amgen-inc-stock/"),
                  (2026, 1, "https://www.marketbeat.com/earnings/reports/2026-4-30-amgen-inc-stock/")]:
    done.append(marketbeat("AMGN", y, q, f"{y}_Q{q}", f"{y} Q{q}", url,
                           f"{raw}/amgn/AMGN_{y}_Q{q}_secondary_verbatim_refetch.md",
                           "earlier file empty or truncated (kept, rejected); page re-fetched and checked", ["amgen"]))
done.append(marketbeat("CPRT", 2026, 2, "FY26_Q4", "FY26 Q4 (fiscal year ends July)",
                       "https://www.marketbeat.com/earnings/reports/2026-9-10-copart-inc-stock/",
                       f"{raw}/cprt/CPRT_FY26_Q4_secondary_verbatim_marketbeat.md",
                       "ROIC page itself contains the agent tool-call line, so its text looks agent-generated from audio "
                       "(kept, rejected); MarketBeat/Quartr transcript used instead", ["copart"]))

# MCHP FY23 Q2: decision from source evidence
roic = "https://www.roic.ai/quote/MCHP/transcripts/2023-year/2-quarter"
st, page, _ = ft.cached_get(roic)
turns = ft.extract_roic(page)["turns"] if st == 200 else []
n_words = sum(len(p.split()) for _, ps in turns for p in ps)
ft.log_attempt(PH, "MCHP", 2022, 3, "fetch ROIC (alternative)", roic, st, "starts mid-CFO as well",
               "", f"{len(turns)} turns, {n_words} words; text begins after a '[Technical Difficulty]' marker")
reason = ("MarketBeat's own transcript begins mid-sentence in the CFO's prepared remarks; ROIC's text begins at the "
          "same point after a '[Technical Difficulty]' marker, so the opening is missing from the call record: partial")
ft.update_result("MCHP", 2022, 3, reason, PH, outcome="partial_only", transcript_quality="partial",
                 add_searches=[f"{TODAY} {roic}: HTTP {st}, {len(turns)} turns, {n_words} words, starts mid-CFO"])
ft.log_attempt(PH, "MCHP", 2022, 3, "status decision", "", "", "partial_only",
               "sp493/full_coverage/raw/secondary_verbatim/mchp/MCHP_FY23_Q2_secondary_verbatim.md", reason)

# Fool 2021 collisions, rebuilt from the cached pages fetched by the 2021 Q1-Q3 pull
FOOL = [("BEN", 2021, 2, "https://www.fool.com/earnings/call-transcripts/2021/08/03/franklin-resources-inc-ben-q2-2021-earnings-call-t/",
         "2021-08-03_franklin-resources-inc-ben-q2-2021-earnings-call-t.html.gz"),
        ("JCI", 2021, 2, "https://www.fool.com/earnings/call-transcripts/2021/07/30/johnson-controls-international-plc-jci-q2-2021-ear/",
         "2021-07-30_johnson-controls-international-plc-jci-q2-2021-ear.html.gz"),
        ("PH", 2021, 3, "https://www.fool.com/earnings/call-transcripts/2021/11/04/parker-hannifin-corporation-ph-q3-2021-earnings-ca/",
         "2021-11-04_parker-hannifin-corporation-ph-q3-2021-earnings-ca.html.gz")]
for tk, y, q, url, cached in FOOL:
    firm = U[tk]
    rawb = gzip.decompress((ROOT / "cache" / "sp493_sources" / "fool" / firm["folder"] / cached).read_bytes())
    info = P.parse_fool_page(rawb.decode("utf-8", "replace"))
    fye = int(firm["fye_month"])
    fy, fq = P.label_from_call(info["call_date"], fye)
    cy, cq = P.calendar_quarter(info["call_date"], fye)
    assert (cy, cq) == (y, q) and info["layout"] == "fool_verbatim", (tk, cy, cq, info["layout"])
    period = f"FY{str(fy)[2:]}_Q{fq}"
    dest = f"sp493/full_coverage/fool_2021/tierA/{firm['folder']}/{firm['folder']}_{period}_call{info['call_date']}.md"
    sha = hashlib.sha256(rawb).hexdigest()
    head = P.header_block(firm, info, url, sha, period, cy, cq, firm["assigned_half"], info["layout"], "2026-11-03")
    note = (f"- **Collision note:** Fool's title calls this Q{info['fool_q']} {info['fool_y']}; the call date gives "
            f"{period}. The 2021 Q1-Q3 pull did not write this page because another page with the same Fool label "
            f"already had the filename; rebuilt {TODAY} from the cached page by recover_phase1.py with sp493_pull.py's "
            "parser and header (cache date 2026-11-03)\n")
    head = head.replace("\n\n---\n\n", "\n" + note + "\n---\n\n")
    if not (ROOT / dest).exists():
        (ROOT / dest).write_text(head + info["body"] + "\n", encoding="utf-8", newline="\n")
    words = len(info["body"].split())
    reason = (f"Fool Tier A page for this slot was never written (filename collision with the 2021 Q1 call); rebuilt "
              f"from the cached page as {Path(dest).name} ({words} words)")
    ft.update_result(tk, y, q, reason, PH, outcome="new_complete", transcript_quality="secondary_verbatim", file=dest,
                     source_publisher="The Motley Fool (verbatim layout)", source_url=url, fiscal_period_label=period,
                     call_date=str(info["call_date"]),
                     add_searches=[f"Fool sitemap discovery (2021 Q1-Q3 pull): Tier A page {url}; cached page sha256 {sha}"])
    ft.log_attempt(PH, tk, y, q, "rebuild Fool page from cache", url, 200, "new_complete", dest, reason)
    done.append(True)

for y, q, name in [(2025, 2, "AMCR_FY25_Q4_secondary_verbatim.md"), (2025, 4, "AMCR_FY26_Q2_secondary_verbatim.md")]:
    ft.log_attempt(PH, "AMCR", y, q, "link file found on disk", "", "", "new_complete", f"{raw}/amcr/{name}",
                   "complete MarketBeat transcript present on disk but absent from the results log; linked by "
                   "reconcile_results.py (2026-11-04) after header and body checks")
print("phase 1 recoveries:", sum(bool(x) for x in done), "of", len(done))
