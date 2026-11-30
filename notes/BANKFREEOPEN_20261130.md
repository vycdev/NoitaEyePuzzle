# Bank-free Separator openings · Step 2107

**The prefix search missed the cost target on all eight practice sheets.** Every true prefix survived, but every resample crossed 2,400 CPU seconds by depth seven. Stage 2 stayed closed and no new readable text appeared. The original puzzle glyphs stayed closed. [Pilot](../results/bankfreeopen_2107_20261130/STAGE1.json) · [Disposition](../results/bankfreeopen_2107_20261130/STAGE2.json)

The archived portfolio and range hashes matched. The fresh Separator16 key replayed all nine bodies and 1,027 cells with zero adjacent doubles. Exhaustive key enumeration on 12 toys gave 42,982 prefix comparisons, including 35,039 partial comparisons. The relaxation rejected 7,309 infeasible comparisons and zero feasible ones. On the practice sheets it kept all 1,288 true prefixes with sizes 8–16 withheld. [Rebuild and round trip](../results/bankfreeopen_2107_20261130/STAGE0.json) · [Toy audit](../results/bankfreeopen_2107_20261130/TOYS.json)

The search orders each cell's choices using word and word-pair equality frequencies from four public-domain English and Finnish books outside the practice set. Every fork-compatible space or letter equality stays eligible. The refuter compares glyph positions within boards between spaces and checks whether their implied card moves fit the permitted support. The matched shuffles permute glyphs independently by clock position and preserve the tree and zero doubles. [Freeze](../results/bankfreeopen_2107_20261130/BF2107_V1_SHA256.json)

| Cells per body | Wrong siblings | Refuted on sheet | Refuted on shuffle | Mean CPU µs per check, sheet / shuffle |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 100 | 10.00% | 9.00% | 8.0 / 7.4 |
| 10 | 527 | 0.95% | 17.46% | 9.7 / 8.9 |
| 15 | 702 | 2.71% | 26.64% | 12.4 / 11.0 |
| 20 | 760 | 0.26% | 63.82% | 15.3 / 10.0 |
| 30 | 1,471 | 5.30% | 100% | 22.8 / 8.7 |

Both columns used the same wrong siblings of the planted path. At depth 30 every shuffled parent had already failed. At that depth the plants rejected 64/414 changes to space placement and 14/1,057 changes to letter equality. [Matched probes](../results/bankfreeopen_2107_20261130/STAGE1.json)

| Sheet | Lexicon rank before pruning | Projected CPU s to truth | Bits over 2,400 s |
| --- | ---: | ---: | ---: |
| 2097 D1 | 2.85×10²⁰³ | 1.72×10¹¹⁹ | 384.9 |
| 2097 D2 | 6.39×10²⁰² | 1.56×10¹⁶⁷ | 544.2 |
| 2097 D3 | 4.23×10²⁰³ | 1.30×10¹⁷⁰ | 553.9 |
| 2097 D4 | 6.44×10²⁰² | 1.15×10¹⁵² | 493.9 |
| 2100 EN1 | 1.33×10²⁰² | 2.83×10¹³⁹ | 452.0 |
| 2100 EN2 | 3.68×10²⁰³ | 4.21×10¹⁵⁰ | 489.1 |
| 2100 FI1 | 3.92×10²⁰³ | 9.74×10¹⁷¹ | 560.1 |
| 2100 FI2 | 3.81×10²⁰³ | 7.30×10¹¹⁷ | 380.3 |

The nine-body tree with forks at 2, 5, 9, 20 and 24 has 161 distinct cells and about 4.60×10²⁰³ full patterns. Space placement contributes 158 bits and letter equality contributes the remaining 518 bits of the count. The full geometry projects **1.59×10¹⁶⁹ hours at two workers**, 556.8 bits above 40 hours. These are order-of-magnitude projections from three small resamples per sheet. Eleven of 24 full-search samples lost all final survivors. The exact depth-five audit put estimates within a factor of 2.03. At depth seven all 24 before-truth estimates were already 2,513–410,597 CPU seconds. [Cost and counts](../results/bankfreeopen_2107_20261130/STAGE1.json) · [Exact shallow check](../results/bankfreeopen_2107_20261130/SHALLOW_AUDIT.json)

Started at 01:15:37 UTC. Metered research used 101.11 CPU seconds, plus unmetered setup smoke checks. Kept 5.94 MB of builds, the lexicon, and replay evidence. No scratch exceeded the cleanup threshold. [Retained files](../results/bankfreeopen_2107_20261130/RETAINED.json) · [Reproduction](../results/bankfreeopen_2107_20261130/REPRODUCE.md)

NEXT: Benchmark a best-first search that ranks whole opening prefixes by cumulative word-pattern likelihood on the eight retained practice sheets.
