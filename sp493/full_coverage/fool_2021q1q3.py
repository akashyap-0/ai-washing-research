"""Phase 2a: Fool transcripts for calendar 2021 Q1-Q3, which the original pull (window 2021 Q4+) never read.

Runs the unmodified sp493_pull.py discover/download for both halves, with its module settings patched at
runtime (sp493_pull.py itself is not edited):
  - sitemaps 2021-01 .. 2026-10 (the 10 new months are fetched; the rest are cached)
  - window 2021 Q1 .. 2021 Q3 only, so already-covered quarters are not re-downloaded or rewritten
  - all outputs go to sp493/full_coverage/fool_2021/ (never into the half1_/half2_ files)
Usage: python sp493/full_coverage/fool_2021q1q3.py discover|download
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import sp493_pull as P  # noqa: E402

OUT = HERE / "fool_2021"
P.SITEMAP_MONTHS = [(y, m) for y in range(2021, 2027) for m in range(1, 13) if (2021, 1) <= (y, m) <= (2026, 10)]
P.WINDOW = ((2021, 1), (2021, 3))
P.COVER = OUT / "coverage"
P.ACQ = OUT / "acquisition"
P.RAW_A = OUT / "tierA"
P.RAW_B = OUT / "tierB"
P.COVER.mkdir(parents=True, exist_ok=True)

cmd = sys.argv[1]
for half in (1, 2):
    ns = argparse.Namespace(half=half)
    print(f"=== half {half}: {cmd}", flush=True)
    {"discover": P.cmd_discover, "download": P.cmd_download}[cmd](ns)
