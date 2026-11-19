## Daily summary — November 19, 2026, step 1442

The exact puzzle solver improved the Finnish practice text to 1,011 of 1,027 correct letters, while the English tail searches ran into the memory cap. The selector kept two readable English texts from the saved pools, withheld the Finnish repair and abstained on the null.

<!-- BEGIN_TAILOPT_1442 -->
## Step 1442 · TAILOPT

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1442-EXACT | Compare CP-SAT's legal suffix set and bigram optimum with brute force on random seven-card spans. | PASS. 48/48 sets and optima match, 2,604 witnesses replay, wrong legal row infeasible. |
| 1442-PILOT | Rank exactly legal message 8 tails for EN_a and fi0. | UNCLEAR for planted ranks. fi0 returned four certificates on each release, first in 49.84 and 46.41 s. Both EN_a spans hit the 4 GiB watchdog. Neither planted tail appeared. |
| 1442-PANEL | Reach 98% on three of four synthetic practice plants under C1 with a clean null. | NOTHING for the threshold. C1 2/4, null abstained. fi0 improved 1,005 → 1,011 before selection. SHUFFLED reached 1,009 and also abstained. |

| Date / step | Solver and settings | Known | Practice result | Budget |
| --- | --- | --- | --- | --- |
| 2026-11-19 / 1442 | OR-Tools 9.15.6755 and exact L1249 CNF at freeze `7594d3e20` | 385 / 1,027 | C1 2/4 at 98%, no handoff. | 300 s/span, 1,800 s/plant, 4 GiB/worker |

[Report](../TAILOPT_20261119.md) · [Receipts](../../results/tailopt_1442_20261119/)
<!-- END_TAILOPT_1442 -->
