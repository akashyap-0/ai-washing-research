# Draft: update to Prof. Schloetzer (A1)

This is the TASK.md draft with every number re-checked against the ledger on 2026-11-07. Send it
yourself, from your own address, and cc Advik.

Advik's Nov 4 email already proposed Friday Nov 13 at 4:15 pm ET. Jason replied that his
undergraduate can code and he'll code some too, but he didn't confirm the time, so this email asks
again.

Attach `sp493/coverage/summary_for_prof.md` and `sp493/coverage/figures/source_mix_by_quarter.png`.
`full_transcript_validation.md` is optional; it's long.

---

**Subject:** AI-washing project: S&P 493 transcripts nearly complete, first results, validation sample

Dear Professor Schloetzer,

Thank you for offering to code with your undergraduate. Here's where things stand.

**Corpus.** For the other 493 S&P 500 firms, 2021 Q1 to 2026 Q2, we have a complete earnings-call
transcript for 10,488 of 10,569 eligible company-quarters (99.2%). Sources:

- official company transcripts: 1,192
- machine transcripts we made from the companies' own recordings: 45, reported separately
- open transcript sites: Motley Fool 3,661, ROIC 2,825, MarketBeat 2,515, others 250

Most of the non-Fool secondary text traces back to one provider, Quartr. We'll treat source as a
stratum, because the mix shifts over time: Fool supplies most of 2021 and almost nothing after
2024. The attached chart shows this.

**Quality checks.**

- Every ROIC and stockanalysis transcript was compared paragraph by paragraph with its published
  page, and the few with dropped paragraphs were re-extracted. MarketBeat is next.
- We set aside pages that carried another company's call, and pages with visible traces of AI
  processing.
- One check is still to do: comparing third-party text with official transcripts of the same
  calls, to confirm it is verbatim.

**First results.** These come from the 4,898 official, Fool and machine transcripts; the
third-party half runs next. The share of call sentences our filter flags as AI-related rose from
0.69% before ChatGPT to 2.16% after (+1.47 points, 95% CI 1.15–1.83). The rise holds within each
source. On a word basis, as you suggested, it's roughly a tenfold increase.

**Your vocabulary question.** We checked older AI vocabulary ("predictive analytics", "cognitive",
"intelligent automation" and similar). It's rare before ChatGPT and doesn't explain the jump. The
bigger issue outside tech is the opposite: about 80% of the pre-ChatGPT "AI" sentences are weak
keyword matches like "model". Your coders' labels will tell us how many are real.

**Validation sample.** Ready to go: about 900 sentences, stratified by period, source, firm and
filter tier, plus a two-page coding guide. Coders don't see which keyword fired. There's an
optional tone column if you want it.

**Gaps.** The 81 open quarters are concentrated in a few firms:

| Firm | Open quarters | Status |
|---|---|---|
| Consolidated Edison | 22 | No public transcript anywhere |
| Vivmark Residential | 13 | Only the company's own replays exist |
| T. Rowe Price | 8 | |
| CRH | 7 | |

We're asking their investor-relations teams.

Could we meet to go over the validation design? Friday, November 13 at 4:15 pm ET would be ideal,
but we're happy to work around your schedule.

Best regards,
Tanush [last name] and Advik Kashyap
