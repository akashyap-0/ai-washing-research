# S&P 493 transcript corpus: final validation

Built 2026-11-04 by `sp493/full_coverage/build_final_ledger.py` (after `reconcile_results.py` and `encoding_repair.py`).

## Verdict

Unclassified eligible slots: 0. Every eligible slot is classified: 8,817 have a canonical complete transcript and 1,755 carry a documented unresolved status with search evidence. **The corpus is not complete**: those 1,755 slots still need manual obtainment, transcription, the missing part, or review (see `transcripts_missing_by_quarter.md` and the queue at its end).

## Panel

| | Slots |
|---|---|
| Expected (493 firms x 22 quarters) | 10,846 |
| Eligible | 10,572 |
| Pre-IPO | 185 |
| Not yet public (VYLR, listed after the window) | 22 |
| Not applicable (no earnings call held) | 67 |

The agent logs marked 208 slots `pre_ipo`. Reconciled against listing evidence: 207 kept as ineligible (185 `pre_ipo` + 22 `not_yet_public` for VYLR) and 1 reclassified as eligible (GEHC 2022 Q4: first standalone call held 2023-01-30, after the 2023-01-04 listing). CEG 2021 Q4 was checked and stays `pre_ipo` (no standalone call found; reported under Exelon). Reorganised successor registrants whose predecessor was already listed (APA, APO, BG, FERG, XOM, VMRK) stay eligible for the whole window. 67 slots are `not_applicable`: BRK.B, NVR and EXPD (22 each) hold no earnings calls, and VMRK 2026 Q2 held none (merger quarter).

## Complete transcripts by quality tier

| Coverage status | Quality | Slots |
|---|---|---|
| existing_complete | secondary_verbatim | 3,658 |
| new_complete | official_verbatim | 1,176 |
| new_complete | secondary_verbatim | 3,983 |
| **all complete** | | **8,817** |

Official text: 1,176; secondary verbatim: 7,641; official captions: 0; official machine transcripts: 0 (phase 4 transcription has not been run).

## Unresolved eligible slots by status

| Status | Slots |
|---|---|
| unavailable_online | 1,114 |
| needs_manual_obtainment | 1 |
| partial_only | 112 |
| audio_available | 125 |
| requires_review | 403 |
| quarantined | 0 |
| **all unresolved** | **1,755** |

Of the unresolved slots, 376 have only a Fool Tier B (LLM-layout) page and 113 have partial material on disk. Across all eligible slots, 1,802 Fool Tier B pages exist; none is counted as complete (where a slot also has a complete transcript, the Tier B page is listed as an alternate).

## Coverage by quarter

| Quarter | Eligible | Complete | % | Official | Secondary | Unresolved |
|---|---|---|---|---|---|---|
| 2021 Q1 | 474 | 457 | 96.4 | 17 | 440 | 17 |
| 2021 Q2 | 475 | 461 | 97.1 | 12 | 449 | 14 |
| 2021 Q3 | 475 | 462 | 97.3 | 13 | 449 | 13 |
| 2021 Q4 | 475 | 406 | 85.5 | 29 | 377 | 69 |
| 2022 Q1 | 476 | 403 | 84.7 | 34 | 369 | 73 |
| 2022 Q2 | 476 | 409 | 85.9 | 29 | 380 | 67 |
| 2022 Q3 | 476 | 390 | 81.9 | 38 | 352 | 86 |
| 2022 Q4 | 477 | 392 | 82.2 | 40 | 352 | 85 |
| 2023 Q1 | 477 | 384 | 80.5 | 58 | 326 | 93 |
| 2023 Q2 | 478 | 396 | 82.8 | 48 | 348 | 82 |
| 2023 Q3 | 480 | 397 | 82.7 | 46 | 351 | 83 |
| 2023 Q4 | 480 | 399 | 83.1 | 46 | 353 | 81 |
| 2024 Q1 | 483 | 402 | 83.2 | 50 | 352 | 81 |
| 2024 Q2 | 484 | 402 | 83.1 | 50 | 352 | 82 |
| 2024 Q3 | 484 | 408 | 84.3 | 44 | 364 | 76 |
| 2024 Q4 | 484 | 407 | 84.1 | 46 | 361 | 77 |
| 2025 Q1 | 485 | 377 | 77.7 | 96 | 281 | 108 |
| 2025 Q2 | 485 | 372 | 76.7 | 96 | 276 | 113 |
| 2025 Q3 | 487 | 374 | 76.8 | 98 | 276 | 113 |
| 2025 Q4 | 487 | 373 | 76.6 | 93 | 280 | 114 |
| 2026 Q1 | 487 | 372 | 76.4 | 98 | 274 | 115 |
| 2026 Q2 | 487 | 374 | 76.8 | 95 | 279 | 113 |

## Companies with zero complete transcripts (12)

ED (Consolidated Edison, 22 eligible), EXE (Expand Energy, 22 eligible), GEHC (GE HealthCare, 15 eligible), MS (Morgan Stanley, 22 eligible), Q (Qnity Electronics, 4 eligible), RVTY (Revvity, 22 eligible), SNDK (Sandisk, 6 eligible), TROW (T. Rowe Price, 22 eligible), VLTO (Veralto, 12 eligible), VMRK (Vivmark Residential, 21 eligible), VRT (Vertiv, 22 eligible), WTW (Willis Towers Watson, 22 eligible)

Firms with no eligible slot at all: BRK.B, EXPD, FDXF, NVR, VYLR.

## Companies with incomplete coverage (170)

| Ticker | Company | Eligible | Complete | Unresolved |
|---|---|---|---|---|
| ED | Consolidated Edison | 22 | 0 | 22 |
| EXE | Expand Energy | 22 | 0 | 22 |
| MS | Morgan Stanley | 22 | 0 | 22 |
| RVTY | Revvity | 22 | 0 | 22 |
| TROW | T. Rowe Price | 22 | 0 | 22 |
| VRT | Vertiv | 22 | 0 | 22 |
| WTW | Willis Towers Watson | 22 | 0 | 22 |
| TPL | Texas Pacific Land Corporation | 22 | 1 | 21 |
| VMRK | Vivmark Residential | 21 | 0 | 21 |
| BF.B | Brown–Forman | 22 | 2 | 20 |
| J | Jacobs Solutions | 22 | 2 | 20 |
| ADI | Analog Devices | 22 | 3 | 19 |
| AEP | American Electric Power | 22 | 3 | 19 |
| AES | AES Corporation | 22 | 3 | 19 |
| AJG | Arthur J. Gallagher & Co. | 22 | 3 | 19 |
| AME | Ametek | 22 | 3 | 19 |
| AMP | Ameriprise Financial | 22 | 3 | 19 |
| AOS | A. O. Smith | 22 | 3 | 19 |
| ARE | Alexandria Real Estate Equities | 22 | 3 | 19 |
| CHRW | C.H. Robinson | 22 | 3 | 19 |
| CL | Colgate-Palmolive | 22 | 3 | 19 |
| CMI | Cummins | 22 | 3 | 19 |
| CNP | CenterPoint Energy | 22 | 3 | 19 |
| ESS | Essex Property Trust | 22 | 3 | 19 |
| ETR | Entergy | 22 | 3 | 19 |
| EVRG | Evergy | 22 | 3 | 19 |
| FE | FirstEnergy | 22 | 3 | 19 |
| HSY | Hershey Company (The) | 22 | 3 | 19 |
| IFF | International Flavors & Fragrances | 22 | 3 | 19 |
| IVZ | Invesco | 22 | 3 | 19 |
| L | Loews Corporation | 22 | 3 | 19 |
| MAA | Mid-America Apartment Communities | 22 | 3 | 19 |
| NI | NiSource | 22 | 3 | 19 |
| PEG | Public Service Enterprise Group | 22 | 3 | 19 |
| PFG | Principal Financial Group | 22 | 3 | 19 |
| PG | Procter & Gamble | 22 | 3 | 19 |
| PKG | Packaging Corporation of America | 22 | 3 | 19 |
| PNR | Pentair | 22 | 3 | 19 |
| PNW | Pinnacle West Capital | 22 | 3 | 19 |
| PWR | Quanta Services | 22 | 3 | 19 |
| REG | Regency Centers | 22 | 3 | 19 |
| TPR | Tapestry, Inc. | 22 | 3 | 19 |
| TRGP | Targa Resources | 22 | 3 | 19 |
| TRMB | Trimble Inc. | 22 | 3 | 19 |
| UNP | Union Pacific Corporation | 22 | 3 | 19 |
| URI | United Rentals | 22 | 3 | 19 |
| WAB | Wabtec | 22 | 3 | 19 |
| WY | Weyerhaeuser | 22 | 3 | 19 |
| XEL | Xcel Energy | 22 | 3 | 19 |
| ZBH | Zimmer Biomet | 22 | 3 | 19 |
| ACGL | Arch Capital Group | 22 | 4 | 18 |
| ACN | Accenture | 22 | 4 | 18 |
| DRI | Darden Restaurants | 22 | 4 | 18 |
| CMG | Chipotle Mexican Grill | 22 | 5 | 17 |
| PEP | PepsiCo | 22 | 5 | 17 |
| WEC | WEC Energy Group | 22 | 5 | 17 |
| AIG | American International Group | 22 | 6 | 16 |
| ATO | Atmos Energy | 22 | 6 | 16 |
| JKHY | Jack Henry & Associates | 22 | 6 | 16 |
| KEY | KeyCorp | 22 | 6 | 16 |
| KEYS | Keysight Technologies | 22 | 6 | 16 |
| PH | Parker Hannifin | 22 | 6 | 16 |
| PNC | PNC Financial Services | 22 | 6 | 16 |
| PPL | PPL Corporation | 22 | 6 | 16 |
| PSA | Public Storage | 22 | 6 | 16 |
| SJM | J.M. Smucker Company (The) | 22 | 6 | 16 |
| TXT | Textron | 22 | 6 | 16 |
| WELL | Welltower | 22 | 6 | 16 |
| WST | West Pharmaceutical Services | 22 | 6 | 16 |
| CEG | Constellation Energy | 18 | 3 | 15 |
| FIS | Fidelity National Information Services | 22 | 7 | 15 |
| GEHC | GE HealthCare | 15 | 0 | 15 |
| XYL | Xylem Inc. | 22 | 7 | 15 |
| PCG | PG&E Corporation | 22 | 8 | 14 |
| TRV | Travelers Companies (The) | 22 | 8 | 14 |
| COHR | Coherent Corp. | 22 | 10 | 12 |
| KIM | Kimco Realty | 22 | 10 | 12 |
| SCHW | Charles Schwab Corporation | 22 | 10 | 12 |
| VLTO | Veralto | 12 | 0 | 12 |
| AMGN | Amgen | 22 | 11 | 11 |
| ES | Eversource Energy | 22 | 11 | 11 |
| FOXA | Fox Corporation (Class A) | 22 | 11 | 11 |
| NSC | Norfolk Southern | 22 | 12 | 10 |
| INTU | Intuit | 22 | 13 | 9 |
| XYZ | Block, Inc. | 22 | 13 | 9 |
| BLK | BlackRock | 22 | 14 | 8 |
| CRH | CRH plc | 22 | 14 | 8 |
| PGR | Progressive Corporation | 22 | 14 | 8 |
| PTC | PTC Inc. | 22 | 14 | 8 |
| AMT | American Tower | 22 | 15 | 7 |
| JPM | JPMorgan Chase | 22 | 15 | 7 |
| KLAC | KLA Corporation | 22 | 15 | 7 |
| KMB | Kimberly-Clark | 22 | 15 | 7 |
| KMI | Kinder Morgan | 22 | 15 | 7 |
| PFE | Pfizer | 22 | 15 | 7 |
| PPG | PPG Industries | 22 | 15 | 7 |
| WFC | Wells Fargo | 22 | 15 | 7 |
| ZBRA | Zebra Technologies | 22 | 15 | 7 |
| GIS | General Mills | 22 | 16 | 6 |
| HD | Home Depot (The) | 22 | 16 | 6 |
| MPWR | Monolithic Power Systems | 22 | 16 | 6 |
| MRVL | Marvell Technology | 22 | 16 | 6 |
| NOC | Northrop Grumman | 22 | 16 | 6 |
| PSX | Phillips 66 | 22 | 16 | 6 |
| SNDK | Sandisk | 6 | 0 | 6 |
| TSN | Tyson Foods | 22 | 16 | 6 |
| WDC | Western Digital | 22 | 16 | 6 |
| WSM | Williams-Sonoma, Inc. | 22 | 16 | 6 |
| WYNN | Wynn Resorts | 22 | 16 | 6 |
| YUM | Yum! Brands | 22 | 16 | 6 |
| AWK | American Water Works | 22 | 17 | 5 |
| FDX | FedEx | 22 | 17 | 5 |
| IDXX | Idexx Laboratories | 22 | 17 | 5 |
| RDDT | Reddit | 10 | 5 | 5 |
| DHI | D. R. Horton | 22 | 18 | 4 |
| KVUE | Kenvue | 13 | 9 | 4 |
| Q | Qnity Electronics | 4 | 0 | 4 |
| WMB | Williams Companies | 22 | 18 | 4 |
| DOC | Healthpeak Properties | 22 | 19 | 3 |
| AEE | Ameren | 22 | 20 | 2 |
| BAX | Baxter International | 22 | 20 | 2 |
| FCX | Freeport-McMoRan | 22 | 20 | 2 |
| FSLR | First Solar | 22 | 20 | 2 |
| GEN | Gen Digital | 22 | 20 | 2 |
| HAL | Halliburton | 22 | 20 | 2 |
| HAS | Hasbro | 22 | 20 | 2 |
| KHC | Kraft Heinz | 22 | 20 | 2 |
| LHX | L3Harris | 22 | 20 | 2 |
| NTAP | NetApp | 22 | 20 | 2 |
| VST | Vistra Corp . | 22 | 20 | 2 |
| AMCR | Amcor | 22 | 21 | 1 |
| AON | Aon plc | 22 | 21 | 1 |
| BSX | Boston Scientific | 22 | 21 | 1 |
| CSGP | CoStar Group | 22 | 21 | 1 |
| ECHO | EchoStar | 22 | 21 | 1 |
| ERIE | Erie Indemnity | 22 | 21 | 1 |
| EXC | Exelon | 22 | 21 | 1 |
| FANG | Diamondback Energy | 22 | 21 | 1 |
| GE | GE Aerospace | 22 | 21 | 1 |
| GS | Goldman Sachs | 22 | 21 | 1 |
| GWW | W. W. Grainger | 22 | 21 | 1 |
| HIG | Hartford (The) | 22 | 21 | 1 |
| HUM | Humana | 22 | 21 | 1 |
| JCI | Johnson Controls | 22 | 21 | 1 |
| KKR | KKR & Co. | 22 | 21 | 1 |
| LOW | Lowe's | 22 | 21 | 1 |
| MCHP | Microchip Technology | 22 | 21 | 1 |
| NCLH | Norwegian Cruise Line Holdings | 22 | 21 | 1 |
| NDSN | Nordson Corporation | 22 | 21 | 1 |
| NRG | NRG Energy | 22 | 21 | 1 |
| NTRS | Northern Trust | 22 | 21 | 1 |
| OKE | Oneok | 22 | 21 | 1 |
| PAYX | Paychex | 22 | 21 | 1 |
| PLD | Prologis | 22 | 21 | 1 |
| PM | Philip Morris International | 22 | 21 | 1 |
| SLB | Schlumberger | 22 | 21 | 1 |
| SNA | Snap-on | 22 | 21 | 1 |
| SOLV | Solventum | 10 | 9 | 1 |
| STT | State Street Corporation | 22 | 21 | 1 |
| STX | Seagate Technology | 22 | 21 | 1 |
| STZ | Constellation Brands | 22 | 21 | 1 |
| TECH | Bio-Techne | 22 | 21 | 1 |
| TMUS | T-Mobile US | 22 | 21 | 1 |
| TWLO | Twilio | 22 | 21 | 1 |
| UBER | Uber | 22 | 21 | 1 |
| UDR | UDR, Inc. | 22 | 21 | 1 |
| UHS | Universal Health Services | 22 | 21 | 1 |
| ULTA | Ulta Beauty | 22 | 21 | 1 |
| WDAY | Workday, Inc. | 22 | 21 | 1 |
| XOM | ExxonMobil | 22 | 21 | 1 |

## Coverage by company (all 493)

| Ticker | Eligible | Complete | Official | Secondary | Unresolved | Pre-IPO / not yet public | No call |
|---|---|---|---|---|---|---|---|
| A | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ABBV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ABNB | 22 | 22 | 9 | 13 | 0 | 0 | 0 |
| ABT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ACGL | 22 | 4 | 1 | 3 | 18 | 0 | 0 |
| ACN | 22 | 4 | 0 | 4 | 18 | 0 | 0 |
| ADBE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ADI | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| ADM | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| ADP | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| ADSK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AEE | 22 | 20 | 19 | 1 | 2 | 0 | 0 |
| AEP | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| AES | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| AFL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AIG | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| AIZ | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| AJG | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| AKAM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALGN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALLE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AMAT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AMCR | 22 | 21 | 17 | 4 | 1 | 0 | 0 |
| AMD | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| AME | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| AMGN | 22 | 11 | 0 | 11 | 11 | 0 | 0 |
| AMP | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| AMT | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| ANET | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AON | 22 | 21 | 6 | 15 | 1 | 0 | 0 |
| AOS | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| APA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APO | 22 | 22 | 8 | 14 | 0 | 0 | 0 |
| APP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APTV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ARE | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| ARES | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ATO | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| AVGO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AVY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AWK | 22 | 17 | 0 | 17 | 5 | 0 | 0 |
| AXON | 22 | 22 | 9 | 13 | 0 | 0 | 0 |
| AXP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AZO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BA | 22 | 22 | 10 | 12 | 0 | 0 | 0 |
| BAC | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| BALL | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| BAX | 22 | 20 | 0 | 20 | 2 | 0 | 0 |
| BBY | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| BDX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BEN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BF.B | 22 | 2 | 0 | 2 | 20 | 0 | 0 |
| BG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BIIB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BKNG | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| BKR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BLK | 22 | 14 | 0 | 14 | 8 | 0 | 0 |
| BMY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BNY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BRK.B | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| BRO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BSX | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| BX | 22 | 22 | 8 | 14 | 0 | 0 | 0 |
| BXP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| C | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| CAH | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| CARR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CASY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CAT | 22 | 22 | 20 | 2 | 0 | 0 | 0 |
| CB | 22 | 22 | 17 | 5 | 0 | 0 | 0 |
| CBOE | 22 | 22 | 1 | 21 | 0 | 0 | 0 |
| CBRE | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| CCI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CCL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CDNS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CDW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CEG | 18 | 3 | 0 | 3 | 15 | 4 | 0 |
| CF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CFG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CHD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CHRW | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| CHTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CI | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| CIEN | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| CINF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CL | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| CLX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CMCSA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CME | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CMG | 22 | 5 | 0 | 5 | 17 | 0 | 0 |
| CMI | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| CMS | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| CNC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CNP | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| COF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| COHR | 22 | 10 | 0 | 10 | 12 | 0 | 0 |
| COIN | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| COO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| COP | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| COR | 22 | 22 | 1 | 21 | 0 | 0 | 0 |
| COST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CPAY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CPRT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CPT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CRH | 22 | 14 | 0 | 14 | 8 | 0 | 0 |
| CRL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CRM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CRWD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CSCO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CSGP | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| CSX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CTAS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CTSH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CVNA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CVS | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| CVX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| D | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DAL | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| DASH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DDOG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DE | 22 | 22 | 18 | 4 | 0 | 0 | 0 |
| DECK | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| DELL | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| DG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DGX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DHI | 22 | 18 | 3 | 15 | 4 | 0 | 0 |
| DHR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DIS | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| DLR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DLTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DOC | 22 | 19 | 0 | 19 | 3 | 0 | 0 |
| DOV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DOW | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| DPZ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DRI | 22 | 4 | 0 | 4 | 18 | 0 | 0 |
| DTE | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| DUK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DVA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DVN | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| DXCM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EBAY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ECHO | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| ECL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ED | 22 | 0 | 0 | 0 | 22 | 0 | 0 |
| EFX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EIX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EL | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| ELV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EME | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EMR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EOG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EQIX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EQT | 22 | 22 | 10 | 12 | 0 | 0 | 0 |
| ERIE | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| ES | 22 | 11 | 0 | 11 | 11 | 0 | 0 |
| ESS | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| ETN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ETR | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| EVRG | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| EW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EXC | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| EXE | 22 | 0 | 0 | 0 | 22 | 0 | 0 |
| EXPD | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| EXPE | 22 | 22 | 8 | 14 | 0 | 0 | 0 |
| EXR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| F | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| FANG | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| FAST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FCX | 22 | 20 | 0 | 20 | 2 | 0 | 0 |
| FDS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FDX | 22 | 17 | 0 | 17 | 5 | 0 | 0 |
| FDXF | 0 | 0 | 0 | 0 | 0 | 22 | 0 |
| FE | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| FERG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FFIV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FICO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FIS | 22 | 7 | 0 | 7 | 15 | 0 | 0 |
| FISV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FITB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FIX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FLEX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FOXA | 22 | 11 | 8 | 3 | 11 | 0 | 0 |
| FRT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FSLR | 22 | 20 | 0 | 20 | 2 | 0 | 0 |
| FTNT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FTV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GDDY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GE | 22 | 21 | 7 | 14 | 1 | 0 | 0 |
| GEHC | 15 | 0 | 0 | 0 | 15 | 7 | 0 |
| GEN | 22 | 20 | 20 | 0 | 2 | 0 | 0 |
| GEV | 10 | 10 | 10 | 0 | 0 | 12 | 0 |
| GILD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GIS | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| GL | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| GLW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GNRC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GPC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GPN | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| GRMN | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| GS | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| GWW | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| HAL | 22 | 20 | 0 | 20 | 2 | 0 | 0 |
| HAS | 22 | 20 | 0 | 20 | 2 | 0 | 0 |
| HBAN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HCA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HD | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| HIG | 22 | 21 | 15 | 6 | 1 | 0 | 0 |
| HII | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HLT | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| HON | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HONA | 1 | 1 | 0 | 1 | 0 | 21 | 0 |
| HOOD | 21 | 21 | 0 | 21 | 0 | 1 | 0 |
| HPE | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| HPQ | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| HRL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HSIC | 22 | 22 | 10 | 12 | 0 | 0 | 0 |
| HST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HSY | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| HUBB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HUM | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| HWM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IBKR | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| IBM | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| ICE | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| IDXX | 22 | 17 | 11 | 6 | 5 | 0 | 0 |
| IEX | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| IFF | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| ILMN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| INCY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| INTC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| INTU | 22 | 13 | 0 | 13 | 9 | 0 | 0 |
| INVH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IQV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IRM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ISRG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ITW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IVZ | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| J | 22 | 2 | 0 | 2 | 20 | 0 | 0 |
| JBHT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| JBL | 22 | 22 | 15 | 7 | 0 | 0 | 0 |
| JCI | 22 | 21 | 5 | 16 | 1 | 0 | 0 |
| JKHY | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| JNJ | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| JPM | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| KDP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KEY | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| KEYS | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| KHC | 22 | 20 | 15 | 5 | 2 | 0 | 0 |
| KIM | 22 | 10 | 7 | 3 | 12 | 0 | 0 |
| KKR | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| KLAC | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| KMB | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| KMI | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| KO | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| KR | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| KVUE | 13 | 9 | 3 | 6 | 4 | 9 | 0 |
| L | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| LDOS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LEN | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| LH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LHX | 22 | 20 | 17 | 3 | 2 | 0 | 0 |
| LII | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LIN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LITE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LLY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LMT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LNT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LOW | 22 | 21 | 5 | 16 | 1 | 0 | 0 |
| LRCX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LULU | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LUV | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| LVS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LYB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LYV | 22 | 22 | 13 | 9 | 0 | 0 | 0 |
| MA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MAA | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| MAR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MAS | 22 | 22 | 14 | 8 | 0 | 0 | 0 |
| MCD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MCHP | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| MCK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MCO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MDLZ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MDT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MET | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MGM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MKC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MLM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MMM | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| MNST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MOS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MPC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MPWR | 22 | 16 | 11 | 5 | 6 | 0 | 0 |
| MRK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MRNA | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| MRSH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MRVL | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| MS | 22 | 0 | 0 | 0 | 22 | 0 | 0 |
| MSCI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MSI | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| MTB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MTD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MU | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NCLH | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| NDAQ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NDSN | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| NEE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NEM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NFLX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NI | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| NKE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NOC | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| NOW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NRG | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| NSC | 22 | 12 | 7 | 5 | 10 | 0 | 0 |
| NTAP | 22 | 20 | 20 | 0 | 2 | 0 | 0 |
| NTRS | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| NUE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NVR | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| NWSA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NXPI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| O | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ODFL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| OKE | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| OMC | 22 | 22 | 15 | 7 | 0 | 0 | 0 |
| ON | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ORCL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ORLY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| OTIS | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| OXY | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| P | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PANW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PAYX | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| PCAR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PCG | 22 | 8 | 5 | 3 | 14 | 0 | 0 |
| PEG | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| PEP | 22 | 5 | 0 | 5 | 17 | 0 | 0 |
| PFE | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| PFG | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| PG | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| PGR | 22 | 14 | 0 | 14 | 8 | 0 | 0 |
| PH | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| PHM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PKG | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| PLD | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| PLTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PM | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| PNC | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| PNR | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| PNW | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| PODD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PPG | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| PPL | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| PRU | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| PSA | 22 | 6 | 3 | 3 | 16 | 0 | 0 |
| PSX | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| PTC | 22 | 14 | 0 | 14 | 8 | 0 | 0 |
| PWR | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| PYPL | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| Q | 4 | 0 | 0 | 0 | 4 | 18 | 0 |
| QCOM | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| RCL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RDDT | 10 | 5 | 5 | 0 | 5 | 12 | 0 |
| REG | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| REGN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RF | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| RJF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RMD | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| ROK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ROL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ROP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ROST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RSG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RTX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RVTY | 22 | 0 | 0 | 0 | 22 | 0 | 0 |
| SBAC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SBUX | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| SCHW | 22 | 10 | 0 | 10 | 12 | 0 | 0 |
| SHW | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| SJM | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| SKYD | 4 | 4 | 0 | 4 | 0 | 18 | 0 |
| SLB | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| SMCI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SNA | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| SNDK | 6 | 0 | 0 | 0 | 6 | 16 | 0 |
| SNPS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SOLV | 10 | 9 | 9 | 0 | 1 | 12 | 0 |
| SPG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SPGI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SRE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| STE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| STLD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| STT | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| STX | 22 | 21 | 7 | 14 | 1 | 0 | 0 |
| STZ | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| SW | 9 | 9 | 0 | 9 | 0 | 13 | 0 |
| SWK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SWKS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SYF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SYK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SYY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| T | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TDG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TDY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TECH | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| TEL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TER | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TFC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TGT | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| TJX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TKO | 12 | 12 | 0 | 12 | 0 | 10 | 0 |
| TMO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TMUS | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| TPL | 22 | 1 | 0 | 1 | 21 | 0 | 0 |
| TPR | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| TRGP | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| TRMB | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| TROW | 22 | 0 | 0 | 0 | 22 | 0 | 0 |
| TRV | 22 | 8 | 5 | 3 | 14 | 0 | 0 |
| TSCO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TSN | 22 | 16 | 1 | 15 | 6 | 0 | 0 |
| TT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TTWO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TWLO | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| TXN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TXT | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| TYL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UAL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UBER | 22 | 21 | 5 | 16 | 1 | 0 | 0 |
| UDR | 22 | 21 | 6 | 15 | 1 | 0 | 0 |
| UHS | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| ULTA | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| UNH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UNP | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| UPS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| URI | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| USB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| V | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| VEEV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VICI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VLO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VLTO | 12 | 0 | 0 | 0 | 12 | 10 | 0 |
| VMC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VMRK | 21 | 0 | 0 | 0 | 21 | 0 | 1 |
| VRSK | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| VRSN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VRT | 22 | 0 | 0 | 0 | 22 | 0 | 0 |
| VRTX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VST | 22 | 20 | 0 | 20 | 2 | 0 | 0 |
| VTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VTRS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VYLR | 0 | 0 | 0 | 0 | 0 | 22 | 0 |
| VZ | 22 | 22 | 17 | 5 | 0 | 0 | 0 |
| WAB | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| WAT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WDAY | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| WDC | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| WEC | 22 | 5 | 0 | 5 | 17 | 0 | 0 |
| WELL | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| WFC | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| WM | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| WMB | 22 | 18 | 15 | 3 | 4 | 0 | 0 |
| WMT | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| WRB | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| WSM | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| WST | 22 | 6 | 0 | 6 | 16 | 0 | 0 |
| WTW | 22 | 0 | 0 | 0 | 22 | 0 | 0 |
| WY | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| WYNN | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| XEL | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| XOM | 22 | 21 | 5 | 16 | 1 | 0 | 0 |
| XYL | 22 | 7 | 2 | 5 | 15 | 0 | 0 |
| XYZ | 22 | 13 | 0 | 13 | 9 | 0 | 0 |
| YUM | 22 | 16 | 0 | 16 | 6 | 0 | 0 |
| ZBH | 22 | 3 | 0 | 3 | 19 | 0 | 0 |
| ZBRA | 22 | 15 | 0 | 15 | 7 | 0 | 0 |
| ZTS | 22 | 22 | 6 | 16 | 0 | 0 | 0 |

## Quarantined files (19)

All in `sp493/full_coverage/quarantine/` (kept locally, not committed); none is counted as complete. Manifest with hashes: `sp493/coverage/quarantine_manifest.csv`.

| Quarantined file | Slot | Problem | Replaced by (different hash) |
|---|---|---|---|
| BDX_FY25_Q1_secondary_verbatim.md | 2024 Q4 | text is another company (cross-agent temp-file collision): Boston Scientific call | sp493/full_coverage/raw/secondary_verbatim/bdx/BDX_FY25_Q1_secondary_verbatim.md |
| CMS_2021_Q4_official_text.md | 2021 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2021_Q4_official_text.md |
| CMS_2022_Q1_official_text.md | 2022 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2022_Q1_official_text.md |
| CMS_2022_Q2_official_text.md | 2022 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2022_Q2_official_text.md |
| CMS_2022_Q3_official_text.md | 2022 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2022_Q3_official_text.md |
| CMS_2023_Q1_official_text.md | 2023 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q1_official_text.md |
| CMS_2023_Q2_official_text.md | 2023 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q2_official_text.md |
| CMS_2023_Q3_official_text.md | 2023 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q3_official_text.md |
| CMS_2023_Q4_official_text.md | 2023 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q4_official_text.md |
| CMS_2024_Q1_official_text.md | 2024 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q1_official_text.md |
| CMS_2024_Q2_official_text.md | 2024 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q2_official_text.md |
| CMS_2024_Q3_official_text.md | 2024 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q3_official_text.md |
| CMS_2024_Q4_official_text.md | 2024 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q4_official_text.md |
| CMS_2025_Q1_official_text.md | 2025 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q1_official_text.md |
| CMS_2025_Q2_official_text.md | 2025 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q2_official_text.md |
| CMS_2025_Q3_official_text.md | 2025 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q3_official_text.md |
| CMS_2025_Q4_official_text.md | 2025 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q4_official_text.md |
| CMS_2026_Q1_official_text.md | 2026 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2026_Q1_official_text.md |
| CMS_2026_Q2_official_text.md | 2026 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2026_Q2_official_text.md |

The 18 CMS files were re-fetched (batch 3 commit 6843c595): the raw files now hold CMS Energy text and differ in hash from the quarantined copies. BDX FY25 Q1 was re-fetched from its MarketBeat URL by `recover_phase1.py` (new file, different hash).

## Integrity exceptions and dispositions (79 rows in `sp493/full_coverage/integrity_dispositions.csv`)

The baseline `integrity_check.py` run flagged 35 files. Each was opened and checked by hand:

| File | Flag | Disposition | Ledger effect |
|---|---|---|---|
| COR_FY23_Q3_official_text.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY21_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY23_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| CCL_FY26_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COST_FY21_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COST_FY21_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2022_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2022_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2023_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2023_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2025_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2025_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2025_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2026_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2026_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SKYD_Q32025_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SKYD_Q42025_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY22_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY22_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY22_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY24_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY26_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY26_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SNA_2025_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | partial source; slot partial_only (as logged) |
| AMGN_2025_Q1_secondary_verbatim.md | no body | invalid_empty | rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md |
| AMGN_2025_Q3_secondary_verbatim.md | no body | invalid_empty | rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md |
| AMGN_2026_Q1_secondary_verbatim.md | short 309 words | invalid_truncated | rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md |
| CPRT_FY26_Q4_secondary_verbatim.md | manual: stray non-transcript line | contaminated | rejected (kept on disk); replaced by the MarketBeat/Quartr transcript (recover_phase1.py) |
| MCHP_FY23_Q2_secondary_verbatim.md | header: source begins mid-CFO remarks | truncated_start | partial material; slot partial_only (recover_phase1.py) |
| TEL_FY23_Q2_official_text.md | orphan file (no log names it) | partial_official_script | kept as an alternate; the complete MarketBeat file is canonical |
| AMCR_FY25_Q4_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | canonical (results log corrected) |
| AMCR_FY26_Q2_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | canonical (results log corrected) |
| AMCR_FY25_Q2_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |
| AMCR_FY25_Q3_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |
| AMCR_FY26_Q1_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |
| AMCR_FY26_Q3_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |

Summary: 32 of 35 flags are false positives of the name check (COR x7, CCL, COST x2, MDLZ x13, SKYD x2, SMCI x6, SNA). SNA 2025 Q1 is the right company but its source begins at the Q&A and was already logged `partial_only`. The other 3 (AMGN 2025 Q1, 2025 Q3, 2026 Q1) are invalid: empty or truncated bodies logged as complete; the logs were corrected, and the slots were then re-fetched (see Recovery changes). Aliases for COR, SMCI and SKYD were added to the checker. The VRSN orphan rows (16) and the 19 quarantine rows are in the CSV, not repeated here.

## Results-log corrections

Made by `reconcile_results.py`; each corrected row keeps its earlier values under `reconciliation`:

- VRSN: `results/VRSN.json` written from the 16 raw file headers (its log was never saved); 16 slots `new_complete`.
- BDX 2024 Q4 / FY25 Q1: `new_complete` -> `requires_review`; the file is quarantined (Boston Scientific text). Ledger: `quarantined`.
- AMGN 2025 Q1, 2025 Q3, 2026 Q1: `new_complete` -> `requires_review` (empty / 309-word bodies).
- CPRT 2026 Q2 / FY26 Q4: `new_complete` -> `requires_review` (agent tool-call line inside the body).
- MCHP 2022 Q3 / FY23 Q2: `new_complete` -> `requires_review` (source begins mid-sentence in the CFO's remarks).
- AMCR 2025 Q2 and 2025 Q4: `unavailable_online` -> `new_complete` (complete MarketBeat files found on disk).

## Recovery changes (after the reconciliation)

Every source checked and every status change since the reconciliation is a row in `sp493/coverage/recovery_log.csv`; each changed results row keeps its previous values in a `history` list.

| Phase | Sources checked / actions logged | Status changes |
|---|---|---|
| recovery-1 | 12 | 9 |

| Slot | Phase | Was | Now | Reason |
|---|---|---|---|---|
| AMGN 2025 Q1 | recovery-1 | requires_review | new_complete | earlier file empty or truncated (kept, rejected); page re-fetched and checked |
| AMGN 2025 Q3 | recovery-1 | requires_review | new_complete | earlier file empty or truncated (kept, rejected); page re-fetched and checked |
| AMGN 2026 Q1 | recovery-1 | requires_review | new_complete | earlier file empty or truncated (kept, rejected); page re-fetched and checked |
| BDX 2024 Q4 | recovery-1 | requires_review | new_complete | earlier file (Boston Scientific text) is quarantined; page re-fetched and checked: BD named, first quarter fiscal 2025, prepared remarks and Q&A |
| BEN 2021 Q2 | recovery-1 | absent | new_complete | Fool Tier A page for this slot was never written (filename collision with the 2021 Q1 call); rebuilt from the cached page as ben_FY21_Q3_call2021-08-03.md (8057 words) |
| CPRT 2026 Q2 | recovery-1 | requires_review | new_complete | ROIC page itself contains the agent tool-call line, so its text looks agent-generated from audio (kept, rejected); MarketBeat/Quartr transcript used instead |
| JCI 2021 Q2 | recovery-1 | absent | new_complete | Fool Tier A page for this slot was never written (filename collision with the 2021 Q1 call); rebuilt from the cached page as jci_FY21_Q3_call2021-07-30.md (10167 words) |
| MCHP 2022 Q3 | recovery-1 | requires_review | partial_only | MarketBeat's own transcript begins mid-sentence in the CFO's prepared remarks (operator, safe harbor and opening remarks absent in the source); ROIC's free page shows only operator turns: partial |
| PH 2021 Q3 | recovery-1 | absent | new_complete | Fool Tier A page for this slot was never written (filename collision with the 2021 Q1 call); rebuilt from the cached page as ph_FY22_Q1_call2021-11-04.md (9740 words) |

Out-of-window log rows ignored: CAT 2026Q3 (plus ARES and LYB rows without a quarter, which are site notes).

## Encoding decisions

`encoding_repair.py` logged 999 files in `sp493/coverage/encoding_repair_log.csv`: the 447 files `mojibake_scan.py` flags (>= 3 markers), 503 with 1-2 markers and 49 official PDF-extracted files that contain single cp1252 bytes.

Evidence: the cached MarketBeat pages for ALL 2024 Q2 and 2025 Q1 (`cache/tmp_all/mbpages2/`) contain the same mojibake sequences as the saved files, so the fault is in the published page, and the raw files faithfully copy it. Raw files were therefore left byte-identical. The repair is a separate, reproducible copy: every well-formed UTF-8-as-cp1252 sequence is decoded back (two passes where text was encoded twice). A copy is accepted only if no marker remains and the file's ASCII text is unchanged, so no word changes.

| Decision | Files in scan set | All logged files |
|---|---|---|
| repaired_copy | 442 | 989 |
| requires_review | 5 | 10 |

`requires_review` files (a byte already lost as U+FFFD, or a no-break space collapsed to a space, so the original character is uncertain):

- AWK_2022_Q3_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- HAL_2025_Q2_secondary_verbatim.md: 6 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- HAL_2026_Q1_secondary_verbatim.md: 6 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- HAS_2025_Q2_secondary_verbatim.md: 16 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- NCLH_2026_Q1_secondary_verbatim.md: 2 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- NRG_2023_Q4_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- ntrs_2025_Q1_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- STZ_FY25_Q4_secondary_verbatim.md: 2 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- tmus_2026_Q1_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- TWLO_2025_Q1_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty

Among canonical complete transcripts: 969 have a repaired copy (still canonical; the ledger column `encoding_repaired_file` points to it). Encoding-`requires_review` files are never canonical.

Judgment call to confirm: only the 2 ALL files could be compared with cached source bytes. For the other repaired files, the evidence is that the decoding is unambiguous and leaves the ASCII text unchanged. They stay counted as complete. If source-byte confirmation is required for every file, the affected slots are the complete rows with `encoding_status = repaired_copy`, and they would move to `requires_review` until the source pages are re-downloaded.

## Other checks

- Ledger rows: 10,846, one per (ticker, year, quarter); every eligible row has a coverage status.
- Every complete row's canonical file exists, is outside `quarantine/`, does not match any quarantined file's hash, and is not a rejected file. No file is canonical for two slots.
- Same call date on two complete slots of one firm: 0 (none).
- Raw files on disk: 5,383. Files no results row names: 23 before this reconciliation (VRSN x16, AMCR x6, TEL FY23 Q2 partial script); 9 after it (TEL_FY23_Q2_official_text.md, AMCR_FY25_Q2_secondary_verbatim.md, AMCR_FY25_Q3_secondary_verbatim.md, AMCR_FY26_Q1_secondary_verbatim.md, AMCR_FY26_Q3_secondary_verbatim.md, AMGN_2025_Q1_secondary_verbatim.md, AMGN_2025_Q3_secondary_verbatim.md, AMGN_2026_Q1_secondary_verbatim.md, CPRT_FY26_Q4_secondary_verbatim.md), all alternates. Each is classified in `integrity_dispositions.csv`.
- Fool Tier A files whose own header names a different call than their slot: 3 (BEN 2021 Q2, JCI 2021 Q2, PH 2021 Q3). The 2021 Q1-Q3 pull named files by Fool's fiscal label, and Fool mislabelled these pages, so each was overwritten by the 2021 Q1 call with the same label. The slots are `requires_review` with the Fool URL to re-download.
- Results logs: 493 for 493 firms (VRSN now included).

## Validator output (rerun after the corrections)

### verify_claims

```
$ python sp493/full_coverage/verify_claims.py  (exit 0)
5252 new_complete rows; 0 with a missing file; 0 pointing into quarantine
493 results logs for 493 firms; firms without a log: []
```

### integrity_check

```
$ python sp493/full_coverage/integrity_check.py  (exit 0)
files 5383 {'official_text': 1273, 'secondary_verbatim': 4110}
suspect 20
   ('sp493/full_coverage/raw/secondary_verbatim/amgn/AMGN_2025_Q1_secondary_verbatim.md', 'no body') -> invalid_empty (rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md)
   ('sp493/full_coverage/raw/secondary_verbatim/amgn/AMGN_2025_Q3_secondary_verbatim.md', 'no body') -> invalid_empty (rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md)
   ('sp493/full_coverage/raw/secondary_verbatim/amgn/AMGN_2026_Q1_secondary_verbatim.md', 'short 309 words') -> invalid_truncated (rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md)
   ('sp493/full_coverage/raw/secondary_verbatim/ccl/CCL_FY26_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/cost/COST_FY21_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/cost/COST_FY21_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2023_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2023_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2025_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2025_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2025_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2026_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2026_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/sna/SNA_2025_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (partial source; slot partial_only (as logged))
unreviewed suspects 0
duplicate bodies []
credential hits in raw files []
4076 ('new_complete', 'secondary_verbatim')
1223 ('unavailable_online', 'none')
1176 ('new_complete', 'official_verbatim')
399 ('requires_review', 'none')
208 ('pre_ipo', 'none')
129 ('audio_available', 'none')
112 ('partial_only', 'partial')
1 ('requires_review', 'secondary_verbatim')
1 ('requires_review', 'official_verbatim')
1 ('requires_review', 'partial')
```

### mojibake_scan

```
$ python sp493/full_coverage/mojibake_scan.py  (exit 0)
files with mojibake (>=3 hits): 447 {'secondary_verbatim': 447}
firms: {'afl': 19, 'nem': 18, 'ffiv': 16, 'incy': 15, 'mdlz': 15, 'mco': 11, 'efx': 9, 'kdp': 9, 'chd': 8, 'so': 7, 'sw': 7, 'ups': 7, 'ldos': 6, 'lulu': 6, 'mcd': 6, 'ndaq': 6, 'ntrs': 6, 'sbac': 6, 'tmus': 6, 'bxp': 5, 'es': 5, 'nxpi': 5, 'p': 5, 'payx': 5, 'phm': 5}
139 sp493/full_coverage/raw/secondary_verbatim/kdp/KDP_2023_Q1_secondary_verbatim.md
132 sp493/full_coverage/raw/secondary_verbatim/tdg/TDG_FY25_Q2_secondary_verbatim.md
94 sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q1_secondary_verbatim.md
89 sp493/full_coverage/raw/secondary_verbatim/ffiv/FFIV_FY25_Q1_secondary_verbatim.md
88 sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q3_secondary_verbatim.md
flagged files with a decision in sp493/coverage/encoding_repair_log.csv 447 of 447 -> {'repaired_copy': 442, 'requires_review': 5}
```

### tests

```
$ python -m unittest discover -s tests  (exit 0)
..........s.
----------------------------------------------------------------------
Ran 12 tests in 0.400s

OK (skipped=1)
```

## Limitations

- Secondary transcripts (MarketBeat/Quartr, ROIC and others) are checked against the call date and fiscal label, not against audio. A few begin after the operator's opening (DASH 2024 Q1 and 2025 Q2, FAST 2025 Q3; noted per row), and VRTX 2026 Q1 is a machine-generated publisher transcript.
- `raw/secondary_verbatim/`, `raw_encoding_repaired/` and `quarantine/` are local only (git-excluded, terms of the source sites); the ledger points to them by path. Official IR texts and Fool files are in the repository.
- Search dates are the date each firm's results log was first committed; the logs carry no per-search timestamps.
- The VRSN log was rebuilt from file headers, so it records sources found but not the searches tried.
- No new collection was run during this reconciliation. Gated or terms-restricted sources (Seeking Alpha, GuruFocus, Insider Monkey, stockanalysis.com and others named in the logs) were not used, so many `unavailable_online` slots likely have a transcript behind a subscription.
- Fool Tier A files were taken as audited by the earlier half-1/half-2 completeness audits and not re-scanned for encoding here.
- The test suite needed `numpy` (declared in `requirements.txt`), which was installed into `.venv`; the `statsmodels` test is skipped because that optional package is not installed.
