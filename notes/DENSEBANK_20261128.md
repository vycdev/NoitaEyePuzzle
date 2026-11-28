# Density-anchored schedule search · Step 2043

**The density bands excluded all seven old sparse minima. The annealer recovered zero of four pilot decks and produced no readable text.** Neither pilot criterion passed, so the fresh-sheet and reader stages stayed closed. The two worst-scoring English plants stayed close to the band's lower edge and farther from their planted schedules than 240 decisions. [Pilot results](../results/densebank_2043_20261128/STAGE2.json)

## Correctness and density

Gate C passed. The unchanged step 2033 scorer and new bank grade identified exactly **66 legal replays among 3,223 schedules** on 24 toys. All **1,461** failed-bank grades matched literal brute force in toy mode, and the large-deck relaxation stayed below or equal to the exact toy grades. All **8/8** archived plant schedules scored zero, returned the planted reset deck and re-encrypted 1,027 glyphs apiece. [Gate C](../results/densebank_2043_20261128/STAGE0.json)

For a candidate with (S) spaces in an (N)-cell body, the band uses the 5th–95th percentiles from public prose windows containing (N-S) letters. The density split is the middle 80% of each held-out edition by normalized character count. These editions are separate from the sheet source books. Starts sample the legal in-band schedules uniformly. The bank grade relaxes the reader constraints only after an anchor-consistent exact fit fails. [English held-out text](https://www.gutenberg.org/ebooks/1342) · [Finnish held-out text 1](https://www.gutenberg.org/ebooks/13691) · [Finnish held-out text 2](https://www.gutenberg.org/ebooks/13920) · [Frozen bands and method](../results/densebank_2043_20261128/FREEZE.json)

## Step 2033 false minima

| Case | Spaces across nine bodies | Summed band | Bodies below band | Old score | New score |
| --- | ---: | ---: | ---: | ---: | ---: |
| price-en3 | 85 | 161–219 | 9 | 2 | 2 |
| price-en4 | 88 | 161–219 | 9 | 2 | 2 |
| price-fi3 | 79 | 114–168 | 9 | 4 | 4 |
| price-fi4 | 81 | 114–168 | 9 | 1 | 948 |
| W4 | 81 | 114–168 | 7 | 1 | 948 |
| Shuffle | 83 | 161–219 | 9 | 2 | 2 |
| Wrong move | 87 | 161–219 | 9 | 2 | 2 |

In the two raised cases the sole anchor-consistent separator was its own forbidden site. The penalty of 947 is the configured reporting cap for that structural impossibility. Across 50 draws per bin per pilot sheet, the medians at distances 8, 32 and 128 were 53–74, 154–234 and 212–407. In-band uniform medians were 336–482. The held-out band admitted 3/4 pilot truths. The first English truth missed four body intervals, each by one space. [Per-body counts and landscape](../results/densebank_2043_20261128/STAGE1.json) · [Bank audit](../results/densebank_2043_20261128/STAGE1_AUDIT.json)

## Frozen pilot

| Case | Best score | Distance to plant | Spaces, best / plant |
| --- | ---: | ---: | ---: |
| price-en1 | 102 | 253 | 161 / 202 |
| price-en2 | 104 | 246 | 161 / 180 |
| price-fi1 | 26 | 188 | 117 / 132 |
| price-fi2 | 40 | 182 | 119 / 132 |
| Shuffle | 90 | 254 | 162 / 202 |
| Wrong move, 12 of 16 arrows | 94 | 255 | 162 / 202 |

Spaces count all body cells. Distances count tied opening decisions once. Both controls use price-en1 as their reference. All six runs took 300 CPU seconds each, or **1,800.005 CPU seconds** over **3,554,491** evaluations. There were **0/4** exact decks, **0/2** legal control replays and **0/4** plants both below the control minimum of 90 and within 64 decisions of truth. The bank penalty fired in **zero** pilot evaluations. The two English minima used the minimum allowed count in every body. The bands blocked the archived sparse minima, yet the pilot still favoured their lower edge. [Seals](../results/densebank_2043_20261128/STAGE2_SEAL.json) · [Gate G disposition](../results/densebank_2043_20261128/STAGE3.json)

The clock began at **21:38:40 UTC**. The pilot reached its graded checkpoint after **1,643.784 awake seconds**. The run used synthetic glyphs only. The first Stage 1 receipt attempt hit a JSON key-format error. The same frozen draws were rerun after the key-format fix. The frozen libraries, six pilot packets, six seals and four evaluator answers are retained locally with hashes. [Receipt correction](../results/densebank_2043_20261128/STAGE1_RECEIPT_FIX.json) · [Retention](../results/densebank_2043_20261128/RETAINED.json) · [Reproduction](../results/densebank_2043_20261128/REPRODUCE.md)

NEXT: Test whether a shared reader-bank loss applied before anchor consistency improves ranking on fresh fixed-density practice schedules.
