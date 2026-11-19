# DECKLADDER2 · step 1457

**The 64-bit solver recovered readable, exact text in both 29-card replays at 3,215 states. The ladder stopped at 31 cards, with 0/4 passing at either frontier and a clean matched null.**

## Same-state replay

The legacy cap is the lesser of the requested beam width and the memory ceiling divided by estimated state bytes, with a minimum of one state when the beam is enabled. The ceiling is 256 MiB at widths up to 20,000 and 1 GiB above 20,000. The frozen packets request 20,000. Each 29-card state stores 20,822 masks plus 184 bytes of estimated overhead. This gives 83,472 bytes per 32-bit state and 166,760 per 64-bit state, yielding caps of 3,215 and 1,609 respectively. The [source diff](../scripts/dl1457_frontier.patch) exposes 3,215 (F1) and 6,430 (F2) as runtime overrides. At 29 cards their full-frontier estimates are 511.3 and 1,022.6 MiB, respectively. [Build and input pins](../results/deckladder2_1457_20261119/STAGE0.json)

| 29-card case, F1 | R2 / C1 correct | First certificate | Certificates | Nodes / evictions | Peak RSS | Stop |
|---|---:|---:|---:|---:|---:|---|
| en0 | 1,027 / 1,027 | 92.82 s | 1 | 424,716 / 269,820 | 682.70 MiB | 600 s cap |
| fi0 | 1,027 / 1,027 | 3.14 s | 1 | 393,293 / 229,703 | 682.53 MiB | Frontier exhausted at 548.35 s |

Each selected key independently replayed all nine messages. All 150 tracked en0 branch records match byte for byte between the original 32-bit run and F1. The raw sequence digests serialize 4-byte or 8-byte masks and cover different run lengths. Comparing the two 64-bit runs, the first difference is frontier occupancy at expansion 2,040 (1,609 versus 1,610). Different nodes are first selected at expansion 31,340, after the legacy frontier has evicted the planted branch at depth 34. The expanded 64-bit frontier returned that branch. [Trace comparison](../results/deckladder2_1457_20261119/TRACE.json) · [Legacy comparison](../results/deckladder2_1457_20261119/BASELINE_DIFF.json)

## 31-card timed ladder

R2 and C1 abstained in all nine 31-card runs. The closest retained certificate had 938/1,027 correct (F1 en0). F1's null exhausted its search with zero certificates or evictions. The timed stop rule withheld 33, 35 and 37. At 31 cards the estimated full frontiers are 546.5 MiB (F1) and 1,093.0 MiB (F2).

| 31-card case | Certificates | Nodes / nodes per second | Evictions | Peak RSS, MiB | Failing link or null result |
|---|---:|---:|---:|---:|---|
| F1 en0 | 600 | 366,615 / 372 | 190,387 | 691.9 | Evicted at depth 83, rank 3,216 |
| F1 en1 | 0 | 44,994 / 37 | 0 | 143.0 | Timed out at depth 3, last rank 66, zero suffix |
| F1 fi0 | 0 | 996,987 / 974 | 377,927 | 692.4 | Evicted at depth 34, rank 3,216 |
| F1 fi1 | 0 | 56,859 / 47 | 0 | 139.6 | Timed out at depth 12, last rank 37, zero suffix |
| F1 null | 0 | 34,125 / 44 | 0 | 140.5 | Clean null, exhaustive |
| F2 en0 | 0 | 522,966 / 436 | 358,935 | 1,241.8 | Evicted at depth 83, rank 6,431 |
| F2 en1 | 0 | 46,437 / 39 | 0 | 143.0 | Timed out at depth 3, last rank 68, zero suffix |
| F2 fi0 | 0 | 909,553 / 758 | 451,336 | 1,247.6 | Evicted at depth 34, rank 6,431 |
| F2 fi1 | 0 | 49,120 / 41 | 0 | 139.7 | Timed out at depth 12, last rank 22, zero suffix |

Cap ranks are the final pre-pop samples in the frozen log. Eviction ranks are exact because the solver removes the worst state immediately after inserting an extra one. [Per-case receipts](../results/deckladder2_1457_20261119/) · [Ladder decision](../results/deckladder2_1457_20261119/LADDER.json)

## Ties before the first suffix character

| Cards | EN first depth / binary ties | FI first depth / binary ties |
|---:|---:|---:|
| 29 | 19 / 0 | 20 / 17 |
| 31 | 55 / 29 | 25 / 20 |
| 33 | 67 / 50 | 87 / 62 |
| 35 | 107 / 81 | 64 / 46 |
| 37 | 222 / 122 | 117 / 70 |
| 43, historical 90% known | 182 / 162 | — |

Each binary tie contributes one to the log₂ of the product of the tied choices along the planted path. A pooled least-squares line for the ten 7/16-known points gives ties = −303.4 + 10.7 × N (R² = 0.787, RMSE = 15.7 ties). Extrapolating predicts about 585 ties at 83 cards. Separate English and Finnish fits predict 796 and 373 (R² = 0.987 and 0.756), so the extrapolation is highly sensitive to the case. The multiplier counts sibling alternatives along one path and gives neither a search-node bound nor a measured result at 83. The historical 43-card point uses 920 known characters and is outside the fit. [Tie audit and fits](../results/deckladder2_1457_20261119/TIES.json)

The committed L1249 generator in `tq1283_common.py` reproduced the four original keys. At each larger N it used fresh pinned seeds, the same texts and 449 supplied prefix positions, readers floor(N × x / 27), and a deck reset per message. All 16 supplied keys passed nine-message replay and all four wrong legal rows were rejected. The four suffix shuffles preserve the known prefixes, suffix histograms and no-repeat condition. [Protocol](../results/deckladder2_1457_20261119/PLAN.json) · [Plant pins](../results/deckladder2_1457_20261119/PLANTS.json) · [Controls](../results/deckladder2_1457_20261119/KEY_CHECKS.json)

## 43-card replay and tracked row

The historical 90%-known English input again timed out with zero certificates and zero evictions. F1 processed 12,723 nodes in 1,200 s, with the planted state still queued at depth 6, last sampled at rank 44 with zero suffix characters. The original processed 12,715 nodes in 1,800 s. Both peaked at 66 states, below even the original 469-state limit. Their first 12,714 logged branch records match byte for byte. The original smaller frontier was irrelevant to this miss. [Rerun receipt](../results/deckladder2_1457_20261119/CASE_wide43_90_en0.json) · [Paired trace](../results/deckladder2_1457_20261119/WIDE43_TRACE.json)

**L1249, names unknown, readers supplied, 29 cards, 7/16 known.** The historical gate was 4/4 exact with a clean null. The 64-bit replay returned 2/2 exact at 3,215 states. Practice runs earn zero fresh-gate credit. The clock started at 06:56:31 UTC with 96.51 GiB free. Timed search ended at 7,283.6 of 12,600 awake seconds. [Clock and artifact manifest](../results/deckladder2_1457_20261119/BULK_MANIFEST.json)

NEXT: Test the 1443 round-robin tie scheduler on the stalled 31-card en1 and fi1 plants and their matched null under a fixed frontier.
