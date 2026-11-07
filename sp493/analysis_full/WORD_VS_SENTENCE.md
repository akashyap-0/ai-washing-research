# Word-based vs sentence-based AI share (B5)

This compares the two measures by quarter. The data is in `word_vs_sentence.csv`, the figure is
`fig_word_vs_sentence.png`, and the code is `summarize.py`.

- **Sentence share:** sentences the filter marks AI (core or weak terms) divided by all sentences,
  averaged over calls.
- **Word share:** words inside the filter's core-term matches divided by all words. Machine
  transcripts also count the filter's lower-case "ai" rule. This measure does not depend on how
  text is split into sentences.

**Status: partial.** The S&P 493 lines use only the 4,898 calls whose text is on this machine.
The 5,590 MarketBeat/ROIC/stockanalysis calls are pending (`COVERAGE.txt`).

## Where the two measures disagree

1. **S&P 493: the word share rises far more than the sentence share.** Relative to the
   pre-ChatGPT mean:

   | Quarter | Word share | Sentence share |
   |---|---|---|
   | 2023 Q2 | 10.6× | 2.9× |
   | 2026 Q2 | 14.7× | 4.6× |

   This is mostly not a word-vs-sentence effect. The word measure counts only core terms. Before
   ChatGPT, 80% of the S&P sentences the filter marks as AI are weak-only matches, mostly a bare
   "model", against 34% after. Those weak hits pad the sentence share's pre-ChatGPT base, so the
   sentence index looks flatter. The core-only sentence share tells the same story as the word
   share: 0.14% to 1.42%, ×10.3 (`summary_pre_post.csv`). The human validation sample (B6) is what
   will say how many of those weak hits are really about AI.

2. **Mag 7: the two measures agree.** Both run about 3.5–4.5× the pre-ChatGPT level from 2023 on.
   Mag 7 AI talk is mostly explicit, so weak hits matter little. The word line includes Amazon,
   whose Whisper units are not sentences and so stay out of the sentence line. Dropping Amazon
   lowers the word index a little (2026 Q2: 3.2× instead of 3.7×).

3. **S&P 493 in 2025–26 should not be read yet.** Fool supplies almost no transcripts after 2024,
   so these calls are currently official company transcripts from a smaller, different set of
   firms:

   | Year | Fool | Official | Machine |
   |---|---|---|---|
   | 2024 | 710 | 194 | 9 |
   | 2025 | 9 | 388 | 7 |

   The late rise may partly reflect which firms publish their own transcripts. Only the full
   corpus, with the third-party text, can show whether S&P 493 AI talk rose, plateaued or fell in
   2025–26.

## Pre/post summary (calls on this machine; firm-bootstrap 95% CI)

| Measure | Before | After | Change |
|---|---|---|---|
| Sentence share | 0.69% | 2.16% | +1.47 pts [1.15, 1.83] |
| Core-only sentence share | 0.14% | 1.42% | +1.28 pts [1.00, 1.62] |
| Word share | 0.012% | 0.117% | +0.10 pts [0.08, 0.13] |

The direction is the same within each source tier: Fool, official and machine.
