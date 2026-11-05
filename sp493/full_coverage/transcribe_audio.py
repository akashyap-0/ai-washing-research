"""Recovery phase 2: local machine transcripts of openly served official earnings-call recordings.

Input   sp493/coverage/audio_probe.csv rows with kind == direct_media (probe_audio.py)
Method  the project's approved workflow (SEARCH_AND_PULL_METHOD.md §2.2 source 4, used for the Mag 7 Amazon calls):
        faster-whisper small.en on CPU, int8, beam 5, language en, VAD filter on (skips hold music / silence).
        Output keeps the Amazon file style: one '[mm:ss] text' line per segment, no speaker labels.
Store   sp493/full_coverage/raw/official_machine_transcript/<firm>/<TK>_<period>_official_machine_transcript.md
        audio kept under cache/sp493_sources/audio/ (gitignored), its SHA-256 in the header.
Standard a file counts as complete (official_machine_transcript) only if all of these hold, else requires_review:
        audio >= 20 min; last transcribed segment reaches >= 90% of the audio duration; 90-220 words per minute;
        company named; a question-and-answer session present; no repetition loop (>= 6 identical consecutive
        segments); not a podcast/recap (checked by the operator/conference-call wording).
Resumable: a slot whose output file exists is only re-checked. Every action goes to recovery_log.csv.
Usage: python sp493/full_coverage/transcribe_audio.py [--limit N] [--only TICKER]
"""
import argparse
import csv
import hashlib
import re
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_tools as ft  # noqa: E402

ROOT = ft.ROOT
PH = "recovery-2"
AUDIO = ROOT / "cache" / "sp493_sources" / "audio"
OUTDIR = "sp493/full_coverage/raw/official_machine_transcript"
MODEL = "small.en"
PARAMS = dict(beam_size=5, language="en", vad_filter=True)
U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
NAMES = {"AEP": ["american electric", "aep"], "FOXA": ["fox"], "NSC": ["norfolk southern"], "ZBRA": ["zebra"],
         "PSA": ["public storage"], "PWR": ["quanta"], "CRH": ["crh"]}


def download(url):
    """Stream the file once into the audio cache (polite: one request, project user agent)."""
    host = urlparse(url).netloc
    name = re.sub(r"[^A-Za-z0-9._-]", "_", unquote(Path(urlparse(url).path).name))[-120:]
    dst = AUDIO / host / f"{hashlib.sha256(url.encode()).hexdigest()[:12]}_{name}"
    if dst.exists() and dst.stat().st_size > 0:
        return dst, 200
    dst.parent.mkdir(parents=True, exist_ok=True)
    time.sleep(ft.DELAY)
    req = urllib.request.Request(url, headers={"User-Agent": ft.UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(str(dst) + ".part", "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
        status = r.status
    Path(str(dst) + ".part").replace(dst)
    return dst, status


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def mmss(t):
    t = int(t)
    return f"{t // 3600:d}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60:02d}:{t % 60:02d}"


def check(segs, duration, tk):
    text = " ".join(s for _, s in segs).lower()
    words = len(text.split())
    last = segs[-1][0] if segs else 0
    run, worst, prev = 1, 1, None
    for _, s in segs:
        run = run + 1 if s == prev else 1
        worst, prev = max(worst, run), s
    names = NAMES.get(tk, []) + [w.lower() for w in re.findall(r"[A-Za-z]{4,}", U[tk]["security"])[:1]]
    qc = {"duration_min": round(duration / 60, 1), "words": words, "wpm": round(words / max(duration / 60, 1), 1),
          "coverage": round(last / duration, 3) if duration else 0, "named": any(n in text for n in names),
          "qa": bool(re.search(r"question[- ]and[- ]answer|first question|next question|your question|"
                               r"(open|turn) (it|the (call|line)) (up )?(for|to) questions|take (your |some )?questions", text)),
          "call": bool(re.search(r"conference call|earnings call|operator|webcast|call is being recorded|"
                                 r"welcome to the", text[:6000])),
          "max_repeat": worst}
    fails = [k for k, ok in (("duration", qc["duration_min"] >= 20), ("coverage", qc["coverage"] >= 0.90),
                             ("wpm", 90 <= qc["wpm"] <= 220), ("company", qc["named"]), ("qa", qc["qa"]),
                             ("call", qc["call"]), ("loop", worst < 6)) if not ok]
    return qc, fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    import faster_whisper
    model = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=12)
    stt = f"faster-whisper {faster_whisper.__version__}, model {MODEL} (CTranslate2 int8, CPU), {PARAMS}"
    probe = [r for r in csv.DictReader(open(ROOT / "sp493/coverage/audio_probe.csv", encoding="utf-8"))
             if r["kind"] == "direct_media" and (not a.only or r["ticker"] == a.only)]
    probe.sort(key=lambda r: int(r["content_length"] or 0))           # small files first
    n = 0
    for r in probe:
        tk, y, q = r["ticker"], int(r["calendar_year"]), int(r["calendar_quarter"])
        u = U[tk]
        period = r["fiscal_period_label"] or f"{y}_Q{q}"
        dest = f"{OUTDIR}/{u['folder']}/{tk}_{period}_official_machine_transcript.md"
        if (ROOT / dest).exists():
            continue
        if a.limit and n >= a.limit:
            break
        n += 1
        url = r["media_url"]
        t0 = time.time()
        try:
            path, st = download(url)
        except Exception as e:
            ft.log_attempt(PH, tk, y, q, "download official recording", url, "", "download failed", "", repr(e)[:300])
            continue
        digest = sha(path)
        segments, info = model.transcribe(str(path), **PARAMS)
        segs = [(s.start, s.text.strip()) for s in segments if s.text.strip()]
        qc, fails = check(segs, info.duration, tk)
        body = "\n".join(f"[{mmss(t)}] {s}" for t, s in segs) + "\n"
        call_date = r["call_date"] or "unknown (not recorded in the results log or the recording URL)"
        meta = [("Company", u["security"]), ("Ticker", tk), ("CIK", u["cik"]),
                ("Fiscal period reported", period), ("Calendar quarter assigned", f"{y} Q{q}"), ("Call date", call_date),
                ("Source tier", "official_machine_transcript"),
                ("Source publisher", f"{tk} official earnings-call recording (company investor relations)"),
                ("Source URL", url), ("Listed on", r["audio_url"]), ("Retrieval date", time.strftime("%Y-%m-%d")),
                ("Audio SHA-256", digest), ("Audio duration", f"{qc['duration_min']} min"),
                ("Speech-to-text", stt), ("Language", "en"),
                ("Text type", "MACHINE TRANSCRIPT - not verbatim and not company-produced; no speaker labels; expect "
                              "errors on names, numbers and technical terms"),
                ("Quality checks", f"{qc}; failed: {fails or 'none'}"),
                ("Limitation", "one '[mm:ss] text' line per recognised segment; silence and hold music skipped by VAD")]
        (ROOT / dest).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / dest).write_text("\n".join(f"{k}: {v}" for k, v in meta) + "\n---\n" + body, encoding="utf-8", newline="\n")
        outcome = "new_complete" if not fails else "requires_review"
        reason = (f"official recording transcribed locally ({stt}); checks {qc}"
                  + (f"; FAILED {fails}" if fails else "; meets the machine-transcript standard"))
        ft.update_result(tk, y, q, reason, PH, outcome=outcome,
                         transcript_quality="official_machine_transcript" if not fails else "none",
                         file=dest, source_publisher=f"{tk} official recording (machine transcript)", source_url=url,
                         add_searches=[f"recording {url} (HTTP {st}, sha256 {digest[:16]}...) listed at {r['audio_url']}"])
        ft.log_attempt(PH, tk, y, q, "transcribe official recording", url, st, outcome, dest,
                       f"{qc}; failed {fails}; {round(time.time() - t0)} s")
        print(tk, y, q, outcome, qc, fails, round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
