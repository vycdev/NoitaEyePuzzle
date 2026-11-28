# Wrong space-decision refutations · Step 2044

**Gate F failed on all four sheets.** With true decisions supplied, the checker rejected most single errors. With later decisions withheld, early wrong branches often hit the CPU cap. Gate G stayed closed, and no readable text appeared. [Gate record](../results/fliprefute_2044_20261128/GATES.json)

### Supplied lookahead

| Deliberate error | Proved empty with no lookahead | Proved empty by 64 decisions | Median / 90th percentile lookahead among proofs |
| --- | ---: | ---: | ---: |
| Any single | 85/160 | 136/160 (85%) | 0 / 64 |
| Tied single | 27/80 | 62/80 (77.5%) | 6 / 64 |
| Untied single | 58/80 | 74/80 (92.5%) | 0 / 16 |
| Adjacent double | 29/40 | 39/40 (97.5%) | 0 / 64 |

Propagation alone gave 160/175 first proofs. In the first quarter of the order, 11/58 single errors died immediately and 41/58 by 64 decisions. All 31 in the last quarter died immediately. Tied errors skewed early, with 51/80 in the first quarter versus 7/80 untied. The table counts proofs at any tested horizon through the given limit. [Lookahead profiles](../results/fliprefute_2044_20261128/STAGE1A.json)

### Withheld continuation

| Sheet | Proved empty | Wrong nodes med / p90 | Added depth med / p90 | True nodes med / p90 | Projected CPU s from observed work |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN2 diagnostic | 12/20 | 1 / 100 | 0 / 69 | 1 / 94 | 8,343 |
| EN11 | 12/20 | 1 / 100 | 0 / 68 | 1 / 104 | 5,654 |
| FI1 | 11/20 | 2.5 / 99 | 1 / 67 | 3.5 / 103 | 6,790 |
| FI2 diagnostic | 8/20 | 81.5 / 107 | 27.5 / 86 | 80 / 94 | 6,622 |

**43/80 (53.75%)** wrong subtrees were proved empty and 37 hit the CPU cap. Of the proofs, 42 took one node and zero extra decisions, and one took four nodes and two extra decisions. Including caps, the median and 90th percentile were **1 / 103 nodes** and **0 / 71 extra decisions**. Tied errors went extinct in **14/40** versus **29/40** untied. Extinctions rose from **6/28** in the first quarter to **15/15** in the last. [Subtree profiles](../results/fliprefute_2044_20261128/STAGE1B.json)

True controls at matched depth also visited **1 / 103 nodes**. Eight returned terminal witnesses, all paired with wrong extinctions. The other 72 hit a schedule or terminal deck cap. Planted-deck replay certifies a continuation at every true root. Caps leave the full wrong-subtree 90th percentiles unresolved. The observed-work projections alone exceed **1,000 CPU seconds** on every sheet. [Matched controls and projection](../results/fliprefute_2044_20261128/STAGE1B.json)

### How the pilot was checked

The rebuilt 2039 executable matched its recorded hash. The 12 six-card seeds agreed with 8,640 deck checks, including four empty cases. The sparse-flag variant passed another 8,640, including six empty cases. Across **1,262** true prefixes, the fitter refuted zero, found 174 witnesses and capped 1,088 times. In 834 prefixes, a window tie pinned a cell beyond a gap. The fitter propagates contiguous flags and checks the later pins during deck replay. [Stage 0](../results/fliprefute_2044_20261128/STAGE0.json)

The seeded sample follows shared openings, then bodies by descending pre-window length, clock by clock, assigning each tied class once. Fits use the supplied move and unit advance, check all nine bodies and use zero named letters. The letter-first search allows 100,000 deck nodes per probe and two million schedule nodes or 20 CPU seconds per subtree. A capped deck probe leaves its branch live. [Frozen plan](../results/fliprefute_2044_20261128/FREEZE.json)

EN2's truth violated two adjacent-space clauses and had zero strict single or adjacent double flips. FI2 violated one and had two strict singles, both untied, and three strict adjacent doubles. Their diagnostic arms retained the archive and waived only those inherited clauses. The strict gate required three eligible sheets, each with at least 18/20 extinct subtrees and a projection of at most 1,000 CPU seconds. [Word-rule audit and gate](../results/fliprefute_2044_20261128/FREEZE.json)

The run started at **21:45:40 UTC** and used **2,183.68 native CPU seconds**. The retained files include the builds, both Stage 1 profiles and the four existing archives. Fresh generation stayed gated. [Retention](../results/fliprefute_2044_20261128/RETAINED.json) · [Replay](../results/fliprefute_2044_20261128/REPRODUCE.md)

NEXT: Test propagation alone on early wrong subtrees from fresh word-legal practice sheets, deferring deck enumeration to completed schedules.
