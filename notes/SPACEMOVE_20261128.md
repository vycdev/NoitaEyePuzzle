# Shared space move across histories · Step 1968

**The new check modestly pruned the synthetic 12-cell portfolios and did not separate Separator16 from either control law.** The best median weight cut was **1.97%**, against the required 90%. W4 and L1249 each had **0/8** zero-survivor sheets at every depth and prior, even within their checked prefixes. Both gates failed. The Eye check stayed closed and no readable text appeared. [Pilot](../results/spacemove_1968_20261128/STAGE2.json)

The figures are medians across 12 Separator16 plants. The signed numbers at deeper depths show the change from the displayed baseline. Each guess count covers the stated share of the remaining prior weight. The CPU column includes generating and checking each ranked schedule.

| Cells | Prior | Schedules, before → retained | Prior retained | 50% guesses, before → after | 90% guesses, before → after | CPU µs per check |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 12 | EN12 | 20,742,342 → 20,705,316 | 98.034% | 70,986.5 → 65,243 | 717,520 → 672,135 | 19.38 |
| 12 | FI12 | 20,742,342 → 20,738,357 | 99.259% | 2,899.5 → 2,705 | 35,783 → 33,553.5 | 21.24 |
| 12 | FI16 | 20,742,342 → 20,738,410 | 99.278% | 3,063.5 → 2,865 | 37,045.5 → 34,899.5 | 21.35 |
| 18 | EN12 | 3.451e13 − 7,122 | 99.996% | 4.590e9 + 410,407 | 8.631e10 + 7,106,141 | 20.51 |
| 18 | FI12 | 3.451e13 − 2,397 | 99.877% | 11,794,366.5 → 11,901,815 | 272,225,065.5 → 272,510,893 | 21.12 |
| 18 | FI16 | 3.691e13 − 2,489.5 | 99.886% | 15,736,943 → 15,859,572.5 | 372,807,258.5 → 373,337,711.5 | 21.25 |
| 24 | EN12 | 1.267e21 − 3,862.5 | 99.999999% | 2.691e15 + 90,993,035 | 1.111e17 + 1,578,563,680 | 26.19 |
| 24 | FI12 | 1.267e21 − 3,315.5 | 99.998669% | 2.258e11 + 20,330,973 | 1.374e13 + 325,435,376 | 29.36 |
| 24 | FI16 | 1.387e21 − 3,387 | 99.998995% | 3.653e11 + 11,693,471 | 2.279e13 + 305,701,128 | 28.27 |

At 12 cells the checked ranks covered a median **95.22–99.14%** of the plant prior weight. All 12 true ranks were in the English prefix, and nine were in each Finnish prefix. At 18 and 24 cells the scan reached at most **3.54%** and **0.0112%** of median weight respectively, with no true rank in the checked prefixes. The untouched tail remained in full. Removing high-ranked weight at these depths moved the 50% and 90% targets farther down the ranked list. [Coverage and cost](../results/spacemove_1968_20261128/STAGE3.json)

Space reads pin a card to a rotating coordinate. Conflicting coordinates across histories require a shared move to touch at least one of the implicated sites. The test links those sites across all histories and requires one common destination for the just-read space card. Thirty toy decks agreed with exhaustive schedule enumeration, and all 16,088 legal toy moves kept their true schedules. The 12 known-key plants replayed all 12,324 cells and passed all 108 planted-schedule checks. The census matched all 216 historical count rows. [Proof](../results/spacemove_1968_20261128/PROOF.md) · [Toys](../results/spacemove_1968_20261128/STAGE1.json) · [Known-key replay](../results/spacemove_1968_20261128/PRACTICE_REPLAY.json)

The 252 censuses checked **52,220,000** ranks in **1,247.311 CPU seconds**. Darwin declined the address-space limit during the first precheck, so the control script was re-frozen before generation with a cooperative RSS guard. Peak RSS was **266 MiB**. The run started November 27 at **23:27:39 UTC** and sealed the pilot at **23:49:48 UTC**. Compact synthetic openings and all seeds remain for replay. The streaming filter was verified on a synthetic checked prefix and its unchecked tail. [Resource amendment](../results/spacemove_1968_20261128/REFREEZE.json) · [Replay commands](../results/spacemove_1968_20261128/REPRODUCE.md) · [Closeout](../results/spacemove_1968_20261128/CLOSEOUT.json)
