"""Recovery phase 3: targeted sweep of open secondary full-transcript sources for unresolved slots.

Earlier agents skipped MarketBeat, ROIC and stockanalysis.com in ~1,000 unresolved slots on terms grounds; the user
approved them on 2026-11-04 (polite automated access, no login). Official IR, SEC 8-K and web searches for these
slots are already documented in the results logs, so this sweep only adds the cleared sources:

  1. ROIC   firm listing /quote/<TK>/transcripts -> (fiscal year, quarter) pages; page title gives the fiscal label
            and call date
  2. MarketBeat  /earnings/reports/<date>-<company slug>-stock/ for the slot's known call date (and the day before /
            after, since MarketBeat dates pages by the results release); slug from the firm's earlier MarketBeat URLs
            or its earnings listing page
A page is accepted only if: its call date maps to the slot's calendar quarter under the project rule
(sp493_pull.calendar_quarter with the firm's fiscal year end); >= 1,500 words; company named; opening remarks and a
Q&A present. Otherwise the attempt is logged with the reason and the slot keeps its status.
Every URL tried is a row in recovery_log.csv; accepted files get a results-log history entry.
Usage: python sp493/full_coverage/sweep_secondary.py [--tickers A,B] [--limit-firms N]
"""
import argparse
import csv
import datetime as dt
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import fetch_tools as ft  # noqa: E402
import sp493_pull as P  # noqa: E402

ROOT = ft.ROOT
PH = "recovery-3"
RAW = "sp493/full_coverage/raw/secondary_verbatim"
U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]
GENERIC = {"inc", "corp", "corporation", "company", "group", "holdings", "international", "the", "and", "technologies",
           "systems", "services", "global", "energy", "financial", "industries", "resources", "brands", "health",
           "solutions", "partners", "trust", "capital", "properties", "realty", "communications", "entertainment"}
PRIORITY = ["ED", "EXE", "MS", "RVTY", "TROW", "VRT", "WTW"]
REJECTED = ROOT / "sp493" / "full_coverage" / "rejected_source_urls.csv"   # pages found to carry another firm's call
BLOCKED = {r["url"] for r in csv.DictReader(open(REJECTED, encoding="utf-8"))} if REJECTED.exists() else set()
STATUS_ORDER = {"requires_review": 1, "unavailable_online": 2, "needs_manual_obtainment": 2, "partial_only": 3,
                "audio_available": 4}


def parse_date(s):
    m = re.search(r"(" + "|".join(MONTHS) + r")\s+(\d{1,2}),\s+(20\d\d)", s or "", re.I)
    return dt.date(int(m.group(3)), MONTHS.index(m.group(1).lower()) + 1, int(m.group(2))) if m else None


# names a firm called itself on calls before a rename (checked against the call openings on the source pages)
FORMER_NAMES = {"EXE": ["chesapeake"], "RVTY": ["perkinelmer", "revitty"], "XYZ": ["square"], "COHR": ["ii-vi"],
                "COR": ["amerisourcebergen"], "SKYD": ["paramount"]}


def names_for(tk):
    sec = U[tk]["security"].lower()
    toks = [w for w in re.findall(r"[a-z][a-z&'.-]{2,}", sec) if w not in GENERIC]
    return list(dict.fromkeys(toks[:2] + [sec.split(",")[0].split(" (")[0]]))


def fiscal_candidates(label, y, q, fye):
    """(fiscal year, quarter) pairs to try: the slot's own label first, then every pair that maps to (y, q)."""
    out = []
    m = re.search(r"FY(\d{2,4})_Q([1-4])", label or "") or re.match(r"(\d{4})_Q([1-4])", label or "")
    if m:
        fy = int(m.group(1))
        out.append((fy + 2000 if fy < 100 else fy, int(m.group(2))))
    for fy in (y - 1, y, y + 1):
        for fq in (1, 2, 3, 4):
            if P.label_quarter(fy, fq, fye) == (y, q) and (fy, fq) not in out:
                out.append((fy, fq))
    return out


def accept(body, tk, call_date, y, q):
    fye = int(U[tk]["fye_month"])
    qc = ft.quality(body, names_for(tk))
    if not qc["named"]:   # former names and self-abbreviations, matched as whole words (added 2026-11-05)
        alts = FORMER_NAMES.get(tk, []) + ([tk.lower()] if len(tk) >= 3 else [])
        qc["named"] = any(re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", body.lower()) for n in alts)
    maps = P.calendar_quarter(call_date, fye) if call_date else None
    if not qc["qa"]:   # analyst Q&A shown by speaker titles (MarketBeat: "Name, Analyst at Firm [hh:mm:ss]") (2026-11-05)
        qc["qa"] = len(re.findall(r"(?mi)^[^\n]{0,60}, [^\n]{0,80}\b(analyst|equity research)\b[^\n]{0,60} at [^\n]{0,80}\[\d", body)) >= 3
    head = body[:1500]
    # stricter opening test (added 2026-11-05): the old one passed Q&A-only text because analysts say "good morning"
    has_open = bool(OPEN_RX.search(head)) and not QA_START_RX.search(body[:600])
    fails = [k for k, ok in (("date", maps == (y, q)), ("length", qc["ok"]), ("company", qc["named"]),
                             ("opening", qc["opening"] and has_open), ("qa", qc["qa"]),
                             ("llm_text", not LLM_RX.search(body))) if not ok]
    return qc, maps, fails


OPEN_RX = re.compile(r"welcome|good (morning|afternoon|day|evening)|standing by|conference call|earnings call|ladies and "
                     r"gentlemen|listen-only|thank you for (joining|attending)|thanks for joining|thank you all for joining|webinar|my name is|investor relations|"
                     r"forward-looking|joining (us|me)|with me (today|on)", re.I)
QA_START_RX = re.compile(r"(will now begin|we'll now begin|now open|begin) the question|^.{0,300}first question", re.I | re.S)
# instruction text from a publisher's LLM post-processing leaking into the page (seen on two ROIC pages): not verbatim
LLM_RX = re.compile(r"Identify speakers: begin each|\{thought|Every paragraph must begin with a speaker label|"
                    r"Never output an unlabeled paragraph|Do not paraphrase, summarize, shorten")


def header(tk, y, q, fiscal, call_date, pub, url, text_type, lim):
    u = U[tk]
    return {"Company": u["security"], "Ticker": tk, "CIK": u["cik"], "Fiscal period reported": fiscal,
            "Calendar quarter assigned": f"{y} Q{q}", "Call date": f"{call_date} (date shown on the source page)",
            "IPO date": "see results log header", "Source tier": "secondary_verbatim", "Source publisher": pub,
            "Source URL": url, "Retrieval date": (ft.cache_meta(url).get("retrieved") or "")[:10], "Text type": text_type,
            "Limitation": lim}


def dest_for(tk, label, y, q, suffix):
    lab = re.sub(r"[^A-Za-z0-9_]", "", (label or "").split(" ")[0]) or f"{y}_Q{q}"
    base = f"{RAW}/{U[tk]['folder']}/{tk}_{lab}_secondary_verbatim"
    return f"{base}.md" if not (ROOT / f"{base}.md").exists() else f"{base}_{suffix}.md"


def record(tk, y, q, slot, dest, url, pub, call_date, fiscal_label, qc, prev):
    reason = (f"sweep found a complete transcript at {pub} ({qc['words']} words, opening and Q&A present, call date "
              f"{call_date} maps to {y} Q{q}); previous status {prev}")
    ft.update_result(tk, y, q, reason, PH, outcome="new_complete", transcript_quality="secondary_verbatim", file=dest,
                     source_publisher=pub, source_url=url, call_date=str(call_date),
                     fiscal_period_label=slot["fiscal_period_label"] or fiscal_label,
                     add_searches=[f"2026-11-04 sweep: {url} accepted ({qc['words']} words)"])
    ft.log_attempt(PH, tk, y, q, "accept", url, 200, "new_complete", dest, reason)


def roic_firm(tk, slots, state):
    sym = tk.replace(".", "-")
    lst = f"https://www.roic.ai/quote/{sym}/transcripts"
    st, page, _ = ft.cached_get(lst)
    links = set(re.findall(rf"/quote/{re.escape(sym)}/transcripts/(\d{{4}})-year/(\d)-quarter", page)) if st == 200 else set()
    ft.log_attempt(PH, tk, "", "", "ROIC listing", lst, st, f"{len(links)} transcript links", "", "")
    fye = int(U[tk]["fye_month"])
    for s in slots:
        y, q = int(s["calendar_year"]), int(s["calendar_quarter"])
        if (tk, y, q) in state["done"]:
            continue
        for fy, fq in fiscal_candidates(s["fiscal_period_label"], y, q, fye):
            if (str(fy), str(fq)) not in links:
                continue
            url = f"https://www.roic.ai/quote/{sym}/transcripts/{fy}-year/{fq}-quarter"
            if url in BLOCKED:
                continue
            st, page, _ = ft.cached_get(url)
            d = ft.extract_roic(page) if st == 200 else {"title": "", "turns": []}
            cd = parse_date(d["title"])
            if not d["turns"]:
                ft.log_attempt(PH, tk, y, q, "ROIC page", url, st, "no transcript text", "", d["title"][:150])
                continue
            body = ft.render_roic(d["turns"])
            qc, maps, fails = accept(body, tk, cd, y, q)
            if fails:
                ft.log_attempt(PH, tk, y, q, "ROIC page", url, st, "rejected", "",
                               f"failed {fails}; title '{d['title'][:120]}'; date maps to {maps}; {qc}")
                continue
            fl = (re.search(r"Q[1-4] FY\d{4}", d["title"]) or [""])[0]
            dest = dest_for(tk, s["fiscal_period_label"] or f"FY{str(fy)[2:]}_Q{fq}", y, q, "roic")
            ft.write_new(dest, header(tk, y, q, f"{fl} (as titled by ROIC)", cd, "ROIC AI (roic.ai)", url,
                                      "verbatim (speaker-labelled transcript text as published by ROIC)",
                                      "Body is the page's transcript turns (speaker name, paragraphs; HTML entities "
                                      "decoded); navigation and summaries excluded; wording unmodified. Raw page bytes "
                                      f"under cache/sp493_sources/pages/. Page title: '{d['title'][:160]}'."), body)
            record(tk, y, q, s, dest, url, "ROIC AI (roic.ai)", cd, f"FY{str(fy)[2:]}_Q{fq}", qc, s["coverage_status"])
            state["done"].add((tk, y, q))
            break


def mb_slug(tk):
    txt = (ft.RESULTS / f"{tk}.json").read_text(encoding="utf-8")
    m = re.findall(r"marketbeat\.com/earnings/reports/\d{4}-\d{1,2}-\d{1,2}-([a-z0-9-]+?)-stock", txt)
    if m:
        return max(set(m), key=m.count), []
    for ex in ("NYSE", "NASDAQ"):
        url = f"https://www.marketbeat.com/stocks/{ex}/{tk.replace('.', '')}/earnings/"
        st, page, _ = ft.cached_get(url)
        found = re.findall(r"/earnings/reports/(\d{4}-\d{1,2}-\d{1,2})-([a-z0-9-]+?)-stock/", page) if st == 200 else []
        ft.log_attempt(PH, tk, "", "", "MarketBeat earnings listing", url, st, f"{len(found)} report links", "", "")
        if found:
            slugs = [s for _, s in found]
            return max(set(slugs), key=slugs.count), sorted({d for d, _ in found})
    return None, []


def marketbeat_firm(tk, slots, state):
    slug, listed = mb_slug(tk)
    if not slug:
        return
    fye = int(U[tk]["fye_month"])
    for s in slots:
        y, q = int(s["calendar_year"]), int(s["calendar_quarter"])
        if (tk, y, q) in state["done"]:
            continue
        dates = []
        if s["call_date"][:10] and re.match(r"\d{4}-\d\d-\d\d", s["call_date"]):
            c = dt.date.fromisoformat(s["call_date"][:10])
            dates = [c, c - dt.timedelta(1), c + dt.timedelta(1)]
        for ld in listed:                                   # listing dates that map to this slot
            d0 = dt.date(*map(int, ld.split("-")))
            if P.calendar_quarter(d0, fye) == (y, q) and d0 not in dates:
                dates.append(d0)
        for d0 in dates:
            url = f"https://www.marketbeat.com/earnings/reports/{d0.year}-{d0.month}-{d0.day}-{slug}-stock/"
            if url in BLOCKED:
                continue
            st, page, _ = ft.cached_get(url)
            d = ft.extract_marketbeat(page) if st == 200 else None
            if not d or not d["turns"]:
                ft.log_attempt(PH, tk, y, q, "MarketBeat page", url, st, "no transcript section", "", "")
                continue
            cd = parse_date(d["date_text"]) or d0
            body = ft.render_marketbeat(d["turns"])
            qc, maps, fails = accept(body, tk, cd, y, q)
            if fails:
                ft.log_attempt(PH, tk, y, q, "MarketBeat page", url, st, "rejected", "",
                               f"failed {fails}; title '{d['title'][:120]}'; date {cd} maps to {maps}; {qc}")
                continue
            dest = dest_for(tk, s["fiscal_period_label"], y, q, "marketbeat")
            ft.write_new(dest, header(tk, y, q, f"{(re.search(r'Q[1-4] \d{4}', d['title']) or [''])[0]} (as titled by MarketBeat)",
                                      cd, "MarketBeat (transcript provided by Quartr)", url,
                                      "verbatim (speaker-labelled, timestamped transcript as published; produced by "
                                      "Quartr, not company-official)",
                                      "Body is the page's transcript section only (speaker, title, timestamp, "
                                      "paragraphs; HTML entities decoded); AI-generated Key Takeaways excluded; wording "
                                      f"unmodified. Raw page bytes under cache/sp493_sources/pages/. Page title: '{d['title']}'."),
                         body)
            record(tk, y, q, s, dest, url, "MarketBeat (transcript provided by Quartr)", cd, s["fiscal_period_label"], qc,
                   s["coverage_status"])
            state["done"].add((tk, y, q))
            break


def stockanalysis_firm(tk, slots, state):
    """3. stockanalysis.com: listing /stocks/<tk>/transcripts/ -> '<id>-q<N>-<year>' pages (Quartr data)."""
    fye = int(U[tk]["fye_month"])
    links, base = [], ""
    for sym in dict.fromkeys([tk.lower(), tk.lower().replace(".", "-")]):
        base = f"https://stockanalysis.com/stocks/{sym}/transcripts/"
        st, page, _ = ft.cached_get(base)
        links = re.findall(rf'href="(/stocks/{re.escape(sym)}/transcripts/\d+-q([1-4])-(\d{{4}})/)"', page) if st == 200 else []
        ft.log_attempt(PH, tk, "", "", "stockanalysis listing", base, st, f"{len(links)} quarterly links", "", "")
        if links:
            break
    by_label = defaultdict(list)
    for path, fq, fy in links:
        by_label[(int(fy), int(fq))].append(path)
    for s in slots:
        y, q = int(s["calendar_year"]), int(s["calendar_quarter"])
        if (tk, y, q) in state["done"]:
            continue
        for fy, fq in fiscal_candidates(s["fiscal_period_label"], y, q, fye) + [(y, q)]:
            for path in by_label.get((fy, fq), []):
                url = "https://stockanalysis.com" + path
                if url in BLOCKED:
                    continue
                st, page, _ = ft.cached_get(url)
                d = ft.extract_stockanalysis(page) if st == 200 else {"turns": [], "title": "", "event_date": ""}
                if not d["turns"]:
                    ft.log_attempt(PH, tk, y, q, "stockanalysis page", url, st, "no transcript text", "", d["title"][:150])
                    continue
                cd = dt.date.fromisoformat(d["event_date"]) if d["event_date"] else None
                body = ft.render_stockanalysis(d["turns"])
                qc, maps, fails = accept(body, tk, cd, y, q)
                if fails:
                    ft.log_attempt(PH, tk, y, q, "stockanalysis page", url, st, "rejected", "",
                                   f"failed {fails}; title '{d['title'][:120]}'; date {cd} maps to {maps}; {qc}")
                    continue
                dest = dest_for(tk, s["fiscal_period_label"], y, q, "stockanalysis")
                ft.write_new(dest, header(tk, y, q, f"{d['event_title']} (as titled by stockanalysis.com)", cd,
                                          "StockAnalysis.com (transcript data credited to Quartr)", url,
                                          "verbatim transcript text as published (sentence-level audio timestamps on the "
                                          "page suggest audio-aligned production; publisher does not say how produced)",
                                          "Body is the page's full-transcript panel (speaker, role, paragraphs of "
                                          "sentences joined by spaces; HTML entities decoded); timestamps and page UI "
                                          "omitted; wording unmodified. Raw page bytes under cache/sp493_sources/pages/. "
                                          f"Page title: '{d['title'][:160]}'."), body)
                record(tk, y, q, s, dest, url, "StockAnalysis.com (Quartr data)", cd, f"FY{str(fy)[2:]}_Q{fq}", qc,
                       s["coverage_status"])
                state["done"].add((tk, y, q))
                break
            if (tk, y, q) in state["done"]:
                break


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", default="")
    ap.add_argument("--limit-firms", type=int, default=0)
    ap.add_argument("--source", default="roic,marketbeat")
    ap.add_argument("--cache-only", action="store_true", help="use cached pages only; send no request to any site")
    a = ap.parse_args()
    if a.cache_only:
        ft.polite_get = lambda url, **k: (-1, "not requested: --cache-only run", None)
    direct = {(r["ticker"], r["calendar_year"], r["calendar_quarter"])
              for r in csv.DictReader(open(ROOT / "sp493/coverage/audio_probe.csv", encoding="utf-8")) if r["kind"] == "direct_media"}
    L = [r for r in csv.DictReader(open(ROOT / "sp493/coverage/full_transcript_coverage.csv", encoding="utf-8"))
         if r["eligibility_status"] == "eligible" and r["coverage_status"] in STATUS_ORDER
         and (r["ticker"], r["calendar_year"], r["calendar_quarter"]) not in direct]
    want = set(a.tickers.split(",")) if a.tickers else None
    by = defaultdict(list)
    for r in L:
        if not want or r["ticker"] in want:
            by[r["ticker"]].append(r)
    order = sorted(by, key=lambda t: (t not in PRIORITY, min(STATUS_ORDER[r["coverage_status"]] for r in by[t]), -len(by[t]), t))
    if a.limit_firms:
        order = order[:a.limit_firms]
    state = {"done": set()}
    for p in ft.RESULTS.glob("*.json"):                     # slots already resolved since the ledger was built
        for o in json.loads(p.read_text(encoding="utf-8")):
            if o.get("outcome") == "new_complete" and o.get("calendar_year"):
                state["done"].add((p.stem, int(o["calendar_year"]), int(str(o["calendar_quarter"]).lstrip("Q"))))
    pre = len(state["done"])
    for i, tk in enumerate(order, 1):
        slots = sorted(by[tk], key=lambda r: (STATUS_ORDER[r["coverage_status"]], r["calendar_year"], r["calendar_quarter"]))
        before = len(state["done"])
        try:
            if "roic" in a.source:
                roic_firm(tk, slots, state)
            if "marketbeat" in a.source:
                marketbeat_firm(tk, slots, state)
            if "stockanalysis" in a.source:
                stockanalysis_firm(tk, slots, state)
        except Exception as e:  # one firm's failure must not stop the sweep
            ft.log_attempt(PH, tk, "", "", "sweep error", "", "", "error", "", repr(e)[:300])
        print(f"[{i}/{len(order)}] {tk}: {len(state['done']) - before} of {len(slots)} recovered "
              f"(total this run {len(state['done']) - pre})", flush=True)


if __name__ == "__main__":
    main()
