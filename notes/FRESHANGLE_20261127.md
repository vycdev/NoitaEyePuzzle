# Fresh Eye angle · Step 1903

**The Eye messages rule out 41 paired columns with a shared non-adjacent reader bank and one spare glyph.** The one frozen reading found **167 clashes** after allowing one exception, against a required **zero**. The score was at the **14.73rd percentile** of 1,999 matched relabels (lower-tail (p=0.1605)). No readable text appeared. Lanes 1–2 can drop this exact branch from their move menus. [Eye receipt](../results/freshangle_1903_20261127/fx1903_EYE.json)

| Candidate | Motivation, nominal cost and control | Closest earlier test and difference |
| --- | --- | --- |
| **41 paired columns with one spare** | Facts 80 and 106 suggest a structural no-double rule with a common reset. The bound is **696 bits**, 71 below 767. Check neighboring clock residues across all bodies against L1249, W4 and window-preserving relabels. | DICE24 step 662 checked fixed parity. READERSTEP1323 checked within-body gap depletion for regularly spaced readers. The new test pools modulo-41 clocks across bodies with an arbitrary non-adjacent set of reader columns. |
| **One six-slot arc for all moves** | Facts 43 and 61 suggest sparse differences. Confining distinct W4 rows to one arc costs at most **758 bits**, nine below 767. Compare cross-body returns near one revolution against equally wide sidebands and the same geometry controls. | Step 870 used a fixed-hold swap on a short arc. LAG83 tested the exact lag. The proposed test uses a return band around one revolution for a shared arc with distinct rows. |
| **One translated oriented three-cycle** | Facts 20 and 71 allow high-rank, noncommuting full moves. One stencil translated separately per letter costs about **732 bits**, 35 below 767. Check a short opening crib against paired wide-rule and relabel controls. | DRIFTRULE1810 tied each compact move's anchor to its reader. Here each row has its own anchor and all rows share one learned shape. |

The paired-column rule was chosen because it yields a linear-time necessary condition under unknown glyph naming. It explains the ordinary cards' zero doubles and still permits noncommuting moves. An ordinary card advances one column each clock, and a rail swap keeps its column. Its emission clocks modulo 41 therefore cannot include neighboring residues if readers occupy non-adjacent columns. A fixed spare can violate the rule, so the score discards the largest single-glyph clash count. [Ledger check and protocol](../results/freshangle_1903_20261127/fx1903_PROTOCOL.md)

| Practice arm | English flags | Finnish flags |
| --- | ---: | ---: |
| Paired columns | 10/10 | 10/10 |
| Distinct L1249 | 0/10 | 0/10 |
| Distinct W4 | 0/10 | 0/10 |
| Independent row relabels | 0/10 | 0/10 |

All **2,164** toy checks agreed with brute force and all **936** known-key messages round-tripped, including 540 from the pilot. The practice admissions retained all 83 glyphs, the exact opening tree and all 18 relabelled windows. Each relabel preserved within-body equality. The first launch exhausted the reserved Finnish passage pool before it emitted scores. The replacement pilot used fresh seeds and a new Finnish edition with the same test and geometry requirements. [Correctness](../results/freshangle_1903_20261127/fx1903_STAGE1.json) · [Pilot](../results/freshangle_1903_20261127/fx1903_PILOT.json) · [Finnish source](https://www.gutenberg.org/ebooks/51673)

The pushed freeze was `d0a145828`. In the Eyes, **71 glyphs** each had at least one clash. Two distinct conflicting glyphs suffice to defeat the one-exception rule. The observed miss multiplies prior odds for the planted law versus each practice control by **1/21**, using Jeffreys-smoothed pilot rates. This comparison and the exact clash bound both concern the stated reader and clock rule. [Freeze](../results/freshangle_1903_20261127/fx1903_FREEZE.json) · [Eye receipt](../results/freshangle_1903_20261127/fx1903_EYE.json)

Start **06:29:26 UTC**. The Eye stage ended after 919.3 awake seconds. The metered work used about **104 CPU seconds**, with an additional **112-second upper bound** charged for the aborted launch. The ignored Finnish source and one-read guard total **271,162 bytes** and are retained for replay and to prevent a second read. [Clock](../results/freshangle_1903_20261127/fx1903_CLOCK.jsonl) · [Closeout](../results/freshangle_1903_20261127/fx1903_CLOSEOUT.json)

NEXT: Pilot the cross-body return band on fresh decks whose distinct moves share one six-slot arc.
