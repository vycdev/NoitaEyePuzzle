# Opening space schedules under Separator16 · Step 1967

**Space schedules survive at every tested depth.** For 1–12-letter words, the nine Eye bodies jointly leave **25,938,578** schedules at 12 cells, **44,146,857,657,516** at 18, and **1,311,891,574,695,999,831,775** at 24. Neither W4 nor L1249 yielded a zero-survivor sheet at any depth or word range. The schedules size the portfolio for lanes 1–2. No readable text appeared. [Eye census](../results/opensched_1967_20261128/STAGE3.json) · [Controls](../results/opensched_1967_20261128/STAGE2.json)

| Body cells | Word prior | Surviving schedules | Prior kept | Guesses for 50% | Guesses for 90% |
| ---: | --- | ---: | ---: | ---: | ---: |
| 12 | English 1–12 | 25,938,578 | 26.70% | 80,120 | 854,863 |
| 12 | Finnish 1–12 | 25,938,578 | 17.62% | 3,621 | 44,559 |
| 12 | Finnish 1–16 | 25,938,578 | 17.96% | 3,775 | 46,013 |
| 18 | English 1–12 | 44,146,857,657,516 | 24.54% | 5,354,788,920 | 102,912,752,746 |
| 18 | Finnish 1–12 | 44,146,857,657,516 | 15.61% | 16,137,425 | 363,438,305 |
| 18 | Finnish 1–16 | 47,075,756,381,803 | 15.87% | 20,157,680 | 467,938,198 |
| 24 | English 1–12 | 1,311,891,574,695,999,831,775 | 10.56% | 2,586,028,228,536,926 | 109,187,559,850,673,657 |
| 24 | Finnish 1–12 | 1,311,891,574,695,999,831,775 | 8.69% | 245,003,409,521 | 15,461,398,772,470 |
| 24 | Finnish 1–16 | 1,437,073,729,912,453,947,100 | 8.95% | 371,254,556,670 | 24,209,515,406,537 |

These are exact counts for the frozen necessary conditions. The cut strips the frame and allows an unfinished last word. Bodies with the same space history share a deck, so at any clock a space occupies either no glyph class or one whole class. A glyph in the same anchor deck cannot recur at consecutive ages with non-adjacent readers, or be a space at two distinct ages. The shared 16-slot permutation across different histories is left unconstrained. The ranked generator returns space offsets and guaranteed cross-body equalities from shared states and reader offsets pinned by spaces. Rankings use word lengths from the public English and Finnish *Kalevala*, applied once per distinct prefix node. [Proof](../results/opensched_1967_20261128/PROOF.md) · [Handoff and commands](../results/opensched_1967_20261128/REPRODUCE.md)

## Practice and controls

All 36 toy survivor sets, ranks and prior coverage thresholds matched exhaustive enumeration. The physical checks covered 1,998 toy sheets. All 72 opening checks retained the planted schedule across eight fresh plants, three depths and three priors. The 216 pilot counts finished without caps. Both controls matched the opening tree, lengths and zero adjacent doubles. W4 retained all 18 step 1961 synthetic window signatures per sheet. Independently keyed L1249 reused the step 1961 source and retained zero exact signatures. The inherited control texts permit longer letter runs than the tested word caps. [Correctness](../results/opensched_1967_20261128/STAGE1_OPT.json) · [Pilot](../results/opensched_1967_20261128/STAGE2.json)

| Cells | English 1–12 true ranks | Finnish 1–12 true ranks | Finnish 1–16 true ranks | Planted prior kept, across native priors |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 5,311–598,030 | 48–136,488 | 42–137,044 | 13.97%–28.38% |
| 18 | 3.67e+09–2.58e+10 | 1.27e+06–1.23e+09 | 1.03e+06–1.41e+09 | 11.92%–24.12% |
| 24 | 8.64e+14–2.14e+16 | 4.25e+08–2.97e+12 | 3.9e+08–2.98e+12 | 7.21%–14.61% |

Every native-prior plant had less than tenfold weighted pruning at 12 and 18 cells. At 24 cells this still held on **4/8** plants with the 1–12 priors and **3/4** Finnish plants with the 1–16 prior, although raw count reduction exceeded tenfold on all eight 1–12 plants.

The run started at **23:05:07 UTC on November 27**. The initial pilot hit caps, so an exact-counting optimization was pushed and verified on the same synthetic sheets before the Eye input was opened. The completed pilot used **158.797 CPU seconds** and the one Eye read and census used **4.116 CPU seconds**. The committed handoff keeps the compact generator input. The ignored 80 KB synthetic packet retains the practice evidence for replay. [Implementation amendment](../results/opensched_1967_20261128/REFREEZE.json) · [Single access](../results/opensched_1967_20261128/EYE_ACCESS.json)
