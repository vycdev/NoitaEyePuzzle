# First glyph inside the deck · Step 2105

**Pure advance, position-only maps and the inventory/doubles exclusion survive at clock zero. The fixed word-reset exclusion remains unresolved under the inside reading.** The pilot passed **0 of 6** cells, so the first glyph's role remains **ASSUMED** and the Eye statistic stayed gated. No readable Eye text appeared.

## Exact checks

Both committed glyph hashes matched step 2101. All four archived satisfying and violating controls passed. A known-key Separator16 sheet from lane 3 replayed all 1,036 cells with an encrypted clock-zero glyph. The exact checks below use only observations already published in the cited receipts. [Intake](../results/frametest_2105_20261130/STAGE0.json) · [Certificates](../results/frametest_2105_20261130/STAGE1.json)

| Exclusion | Inside-frame verdict | CPU s |
| --- | --- | ---: |
| Pure advance | **Holds.** E3's glyph 47 repeats at clocks 20 and 102, forcing adjacent sites even with separate resets. E1 clock 66 and W1 clock 67 repeat glyph 25 under the common-reset comparison. The 35 phase constraints for glyphs 64 and 13 still require at least 28 readers across all 82 placements. | 0.0008 |
| Position-only maps with universal no doubles | **Holds.** There are 59 overlaps across 46 neighboring clock pairs. Omitting E1/W1 leaves 47 across 38. All three period-83 witnesses shift by one. | <0.001 |
| Fixed reset at spaces, 1–12-letter words | **Unresolved.** The necessary-condition model permits a completion of 209 published cells, the opening tree and 17 published window inequalities. The full-glyph check requires access beyond the Stage 3 rule. Stripping a letter can change the initial word age while later space resets still return to age zero, so the stripped proof does not transfer. | 15.866 |
| Inventory and adjacent doubles | **Holds.** 1,036 cells, 83 labels and zero doubles in 1,027 pairs. The nine new pairs add zero repeats. | <0.001 |

With a common reset deck `Q` and fixed sites `r`, each body adds `Q[r(a_i)] = h_i` at clock zero. In message order the first glyphs are 50, 80, 36, 76, 63, 34, 27, 77 and 33. They require nine distinct tokens and allow at most one space. Clock one requires `Q[(P_a(r(b)) + 1) % 83] = 66` in each body. `P_a` is the identity for a letter and the Separator move for space. If all nine starts are letters, all bodies have the same advanced deck at clock one. A relabelled known-key witness meets the nine published first glyphs, the shared 66 and all 36 published fork lengths measured from clock one. It certifies those constraints. [Witness checks](../results/frametest_2105_20261130/STAGE0.json)

## Power pilot

Sixty paired synthetic sheets use the published lengths and opening tree, two public books per language, 27 separated readers and the universal no-double guard. The paired arms share the entire encrypted suffix through a one-step rotation of the starting deck. Each OUTSIDE label set is uniform over the distinct labels allowed by the joined boundary. The frozen score weights first-glyph returns through clock 12 by the separated-reader probabilities and ranks the sum against all 293,052,087,900 external label sets. The planted effect passed with scores 45 and 0. [Freeze](../results/frametest_2105_20261130/FREEZE_V2.json) · [Pilot](../results/frametest_2105_20261130/STAGE2.json)

| Correct calls out of 10 | EN8 | EN12 | EN16 | FI8 | FI12 | FI16 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| INSIDE | 3 | 1 | 1 | 3 | 1 | 3 |
| OUTSIDE | 10 | 8 | 7 | 10 | 9 | 10 |

The pilot took **9.361 CPU s**. The first frozen generator stopped at an inventory assertion after 19 pairs. A replacement freeze conditioned on observing all 83 labels in the shared suffix and used fresh seeds with the same score and gate. A stronger test needs a suffix-based predictor for the 26 cards immediately preceding ordinary reader sites in the stripped reset deck. With those cards supplied, all INSIDE labels belong to that set and a matched OUTSIDE set passes with probability `C(26,9) / C(82,9) = 0.00001066`. A larger synthetic sample could refine the measured power of the 12-clock score.

The Eye crib screen and eh1991-v1 retain the external-frame assumption. A separately gated inside variant would add one opening cell per body, shift the original opening tree by one, enforce distinct initials and repeat the full word-reset check. An equal-cost repeat would take the step 2100 projection from 9.4–10.2 to about 18.7–20.3 hours at two workers. That estimate assumes equal throughput and equal shortlist sizes. [Stage 3](../results/frametest_2105_20261130/STAGE3.json) · [Step 2100 cost model](../results/cribgate_2100_20261129/EYE_PLAN_COST.json)

UTC start was November 29 at 23:59:40. One worker ran all stages. The first filename inventory traversed the results tree. Subsequent experiment inputs used named paths. The source books, 60 pilot pairs, effect fixture and 19 aborted-generation pairs remain in ignored storage. [Retention and timing](../results/frametest_2105_20261130/CLOSEOUT.json)
