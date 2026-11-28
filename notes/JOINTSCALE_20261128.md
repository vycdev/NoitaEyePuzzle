# Joint lazy SAT size test for Separator · Step 2032

**No readable recovery appeared.** At 31 cards, the English and Finnish practice sheets and both matched shuffles reached the CPU cap without a legal key. The 27-card English diagnostic found a legal key that replayed all nine bodies. Its spaces agreed with the planted text at **335 of 429 cells**, so no naming of the reader sites can recover more than **78.09%** of the planted characters with that key. [Pilot](../results/jointscale_2032_20261128/PILOT.json) · [Diagnostic](../results/jointscale_2032_20261128/DIAGNOSTIC.json)

| Cards and case | Result | CPU s | Proposals | Median / max learned clause |
| --- | --- | ---: | ---: | ---: |
| 31 English | Cap | 600.345 | 572 | 27 / 78 |
| 31 English shuffle | Cap | 600.332 | 604 | 27 / 80 |
| 31 Finnish | Cap | 600.440 | 821 | 28 / 77 |
| 31 Finnish shuffle | Cap | 600.430 | 796 | 26 / 70 |
| 27 English diagnostic | Legal key with a different text | 51.693 | 989 | 25 / 65 |

The 31-card median was **600.392 CPU seconds** on the two practice sheets, with both recovery times censored. The 27-card diagnostic was a single case. No deck size reached three recoveries in four sheets. The pilot gate closed the 900-second ladder and left the 83-card extrapolation, long-job proposal and three Stage 3 prices unmeasured. No control produced a legal key and both control searches remained unresolved at the cap. No sampled check established a first forced space or move arrow on any sheet. Capped rows use the last saved proposal and clause counts. [Decision](../results/jointscale_2032_20261128/STAGE1.json) · [Ladder](../results/jointscale_2032_20261128/STAGE2.json) · [Stage 3](../results/jointscale_2032_20261128/STAGE3.json)

## Practice sheets and checks

The worker received nine synthetic glyph sequences, the deck and move sizes, and the public rules. It guessed the reset deck, move arrows, reader sites and spaces together. Every body advanced one card at each cell and reset at the beginning. The space alone applied the derangement after advance. Shared glyph prefixes shared chart variables. The solver enforced no adjacent spaces and a limit of 20 letters between spaces. Its first complete candidate had to reproduce all nine bodies. The evaluator required a single bijection of the returned reader names to recover the planted text, with space fixed. A different-text fit would be counted separately. [Freeze](../results/jointscale_2032_20261128/FREEZE.json)

Twenty-seven nonadjacent reader sites require at least 54 cards. The 27–47-card sheets use distinct readers and condition the sampled excerpts on having zero adjacent repeated glyphs. The 59–83-card sheets also use the archived separated bank and post-space no-double guard. The two rules change the model across the 47–59 step. The source uses fresh sampled fragments from the four held-out English and Finnish books pinned by step 2000. It splices the fragments at the scaled opening forks and resets independently for each body. Shuffles preserve each body's counts, the exact opening forks and zero adjacent repeats. [Practice draws](../results/jointscale_2032_20261128/STAGE0_ROUNDTRIPS.json)

| Cards | Moved cards | Cells across nine bodies | Nominal key bits | Glyph bits |
| ---: | ---: | ---: | ---: | ---: |
| 27 | 5 | 429 | 203.28 | 2,039.85 |
| 31 | 6 | 493 | 243.33 | 2,442.42 |
| 39 | 8 | 595 | 313.28 | 3,144.81 |
| 47 | 9 | 679 | 375.47 | 3,771.57 |
| 59 | 11 | 741 | 433.82 | 4,359.04 |
| 71 | 14 | 896 | 548.27 | 5,510.17 |
| 83 | 16 | 1,028 | 652.27 | 6,553.54 |

The key count uses one rotation-normalized reset and reader assignment per coordinate key, with the selected support and its derangement. Like the 652-bit reference, it counts the nominal bank and move menus before conditioning on the generated zero-double sheets and before collapsing finite-message equivalents. Glyph bits count all cells at log₂(n) each, including shared openings, for a ratio of 9.950–9.965%. [Counting rule](WIDESEP_20261128.md) · [Scaled frames](../results/jointscale_2032_20261128/STAGE0.json)

The pinned step 2026 rebuild replayed all 1,027 archived glyphs. All 14 known-key sheets passed physical re-encryption and the joint SAT chart check. The 16 exhaustive toys used 5–8 cards and 2–4 readers. The oracle examined 3,802,200 reset/move pairs, found 8,273 legal named keys across 1,329 reset/move projections, and verified all 5,142 learned clauses against every legal key on their own sheets. The clauses depend on chart positions, space decisions and move arrows. The first-fix diagnostic periodically tests the opposite decision with SAT unit propagation. [Archive replay](../results/jointscale_2032_20261128/STAGE0_ARCHIVE.json) · [Toy oracle](../results/jointscale_2032_20261128/STAGE0.json)

## Closeout

The run started at **19:35:29 UTC** and checkpointed the final gate decision at **1,804.12 awake seconds**. The five timed workers used **2,453.24 CPU seconds** in total, with at most two concurrent workers and **375 MiB** peak resident memory per worker. The frozen build was pushed as `c09967e91` before the pilot draw. The two frozen source copies, 19 solver packets, separate synthetic evaluator keys, and sealed run logs occupy **435 KiB** of ignored local storage. The initial filename inventory was broader than the repository's exact-path rule and returned tracked filenames only. All data reads used pinned public or synthetic inputs. [Closeout](../results/jointscale_2032_20261128/CLOSEOUT.json) · [Retention](../results/jointscale_2032_20261128/RETAINED.json) · [Tracked row](../results/jointscale_2032_20261128/TRACKED_ROW.json)

NEXT: Test whether a frozen language score can distinguish planted readings from legal alternative replays and matched shuffles at 27 cards.
