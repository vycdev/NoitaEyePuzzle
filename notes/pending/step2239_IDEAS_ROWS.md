# Step 2239 — rows for the ledger (lane 3, gathering only)

Two-sentence summary for `notes/IDEAS.md`: I read fifty-one of this repository's own notes, from the eight October
design notes through the fifteen November family-closing notes, the A27 queue records and the fifteen oldest
notes that mention an untested idea but are cited nowhere in this ledger, and I classified every unrun test line
as already covered, already tested, or never queued. Fourteen concrete tests are unqueued — the cheapest are a
one-hour retry of the Finnish 24-opening window pilot on the detector's verified four-cell segments only, the
anonymous-reader-bank count of forced reset coordinates that two notes both list as their next task and neither
ran, and a boundary-aware opening generator, because the 2017 ladder could not place either Finnish sheet since
both begin with a space. I also found one unresolved numeric conflict: the "W price" is quoted at
34.445/36.947 bits in step 882 and at 36.489/40.436 bits in step 886 with different components, and neither
note regrades the other. Nothing was tested, no glyph was counted, and no readable text appeared.

## Tier 1 rows

| Idea | Hypothesis | Expected observation | Test | Result | Numbers |
| --- | --- | --- | --- | --- | --- |
| I2239-1 | The window power failure is caused by the false copy segments, not by the copy idea | A run on the detector's verified four-cell segments only either reads the Finnish 24-opening pilot or caps with no false segments left to blame | Frozen 900 s rerun on `SOFTWINDOW_20261128.md:21` subsets | NOTHING (gathering; unrun) | 3 false / 1 true segment dropped on FI; 437.17 s was the full-window read; ledger hits 0 |
| I2239-2 | The 246 copy ties force few reader sites before search | Chart propagation forces ≤3 sites beyond the space-zero gauge, so the windows cannot seed the reader bank | Propagate the 246 ties with no deck and no move | NOTHING (gathering; unrun) | cap-time counts 3/27, 1/27, 5/27 sites (1972); 246 pairs |
| I2239-3 | Separator glyphs can be disjoint from letter glyphs | A legal 83-glyph sheet exists with 27 separator glyphs disjoint from letters, or a counting impossibility follows | Exhaustive generator check with opening tree and no doubles | NOTHING (gathering; unrun) | ledger hits 0; WIDESEP widened readers but never tested glyph disjointness |
| I2239-4 | Three extra branching vertices is minimal even under reset changes and leaf deletion | No nine-leaf refinement attains 2 extra vertices under arbitrary reset placement | Small exhaustive search over nine-leaf trees | NOTHING (gathering; unrun) | 3 attained under the restricted refinement; totals 267 vs 270 across two refinements |
| I2239-5 | Uncribbed suffix membership is the third missing bombe correlation | Suffix pruning keeps 0 false true-crib rejections and lifts 24-crib rejection from 21.5 % | Add suffix propagation to the 2029 bombe | NOTHING (gathering; unrun) | current 4.67/8.61/13.90/20.80 %; 78.5 % undecided at 24 |
| I2239-6 | The affine menu stopped before the certificates would appear | A length-7 word refutes A–E or W1→E2, or none through 7 sharpens the bound | Extend the frozen 1..6 scan (34^7 ≈ 5.3×10¹⁰ nodes with the same pruning) | NOTHING (gathering; unrun) | 10-map affine maximum; 6 maximum subsets; M8⁻¹M9 is length 2 |
| I2239-7 | The chart count is the real constraint on a coset reading | B = 3 constructible or B ≥ 5 proved, replacing 3 ≤ B ≤ 19 | SAT/ILP over the 18 saved maps | NOTHING (gathering; unrun) | union 81+1+1; 2,480 identity words; 396 certified |
| I2239-8 | Folding's map cost is predictable before encryption | Predicted R/J/M within ±1 median of the measured fold on a fresh cohort | Source-only prediction then encryption | NOTHING (gathering; unrun) | fold adds 484.36/199.22 equal pairs; median M 12→11 at G33 |
| I2239-9 | Space clocks before the first unknown update can force reset coordinates | ≤2 forced positions (no seed) or ≥6 (usable seed) with the anonymous reader bank | Count forced reset coordinates on retained sheets | NOTHING (gathering; unrun) | same NEXT written at 2067 and 2081; 3,210/8,216 reset-frame reads |
| I2239-10 | The chosen cover's Huffman cost is not the minimum expected advice | The 6/4 expected bits at length 2 drop under an optimal cover, or 1.5 is confirmed | Small DP over all compatible covers | NOTHING (gathering; unrun) | 3 states / 2 bits lower bound; ≤83! / 414 bits upper |
| I2239-11 | The 2017 zero-rank result is an artefact of an opening generator that forbids leading spaces | A boundary-aware generator places both Finnish sheets in support at the 1–3-space rungs | New generator, same sheets, same ladder | NOTHING (gathering; unrun) | 1/2/3/5/8 spaces 0/4; full pre-window 3/4 (26,0,0,0 swaps) |
| I2239-12 | The bank-and-support law's description cost decides whether 36–40 bits is a lower bound | A complete description code adds few bits (door holds) or ≥10 bits (prices are lower bounds) | Bookkeeping over the frozen grid | NOTHING (gathering; unrun) | 34.445/36.947 (882) vs 36.489/40.436 (886) |
| I2239-13 | The Eye's 13-run profile is outside a fresh K0 band | The 97.5 % Lmax endpoint stays near 7 with the joint event near 0/384 on held-out books, or the fresh band reaches Lmax ≥13 and the discriminator role is lost | Fresh allocation + the same counter and pair deletion | NOTHING (gathering; unrun) | K0 1/384 Lmax ≥13, joint 0/384; Eye 13/2/1/26-of-83 |
| I2239-14 | Short-prefix row constraints can admit the four missed true sites | The four misses (true ranks 69/72/74/74) enter the admitted set, so ≥7/8 true sites pass; otherwise the ranker, not the 64-site cut, is at fault | Prune rows before the cutoff on the eight opened step-2095 sheets | NOTHING (gathering; unrun) | 4/8 true sites admitted in the 2098 race; ranks 69–74 outside the starting 64 |

## Information rows (for the ledger's record section)

| Item | Values | Pointers |
| --- | --- | --- |
| W price conflict | 34.445/36.947 vs 36.489/40.436 bits; latest independent sample absent from ledger | `ALPHABET_GUARD_DOORS_20261102.md:48-60`; `ALPHABET_DOOR_REDTEAM_20261102.md:40,49`; `IDEAS.md:33465` |
| Detector precision vs 246 exact ties | 90.97 % precision, 86.30 % recall; 246 pairs used as equalities | `WINDOWJOIN_20261128.md:7`; `WINDOWCRIB_20261128.md:7` |
| Altered-tree totals | 270 (438/402) vs 267 (486), reconciled | `A3_FRAMING_TOPOLOGY_INDEPENDENT_REPLAY_20261030.md:7`; `A3_FRAMING_COMPLETE_INDEPENDENT_CENSUS_20261030.md:25` |
| Aggregate depth vs per-body depth | 56/54 aggregates; per-body unavailable | `A27_EYE_RUN_FINAL_20261103.md:37`; `B2EYE_JOINTLONG_20261103.md:15` |
| Shared gate books | Four A27 rule passes on four books | `A27_EYE_RUN_REST_20261103.md:16`; `A27_EYE_RUN_FINAL_20261103.md:16` |
| Tail 2/4 vs gate 0/4 | 1,026/1,024 chars vs best 1,005/1,027 (97.86 %) | `ACTJOB_20261110.md:3,81`; `ACTGATE_20261110.md:3,22` |
| Width-83 sequencing | "All six searches are pending" beside a results table | `WIDTH83_20261125.md:5-19,21,29` |
| Zero-read extrapolation | 13.04 log10 s at 43 cards from one 9-card censoring | `ZEROREAD_20261125.md:41,43-49` |
| Bank coverage notation | 25 of 26, missing rows 14 and 23 were used | `BANK2_20261117.md:5,16`; `BANKBEST_20261117.md:17` |
| Window-tie crosswalk | 378 (109+17+252), 404 (109+32+263), 365, 269, 246 are all called copy/window ties; no crosswalk; S3 isolates 28/35 while U connects 83 only through window 17 | `EYE_FACTS.md:29-30`; `WINDOWLEGAL_20261128.md:22`; `WINDOWIMPLY_20261128.md:17-19`; `ORBITS_20261116.md:3,24-25` |
