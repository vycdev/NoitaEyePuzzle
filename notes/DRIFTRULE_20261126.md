# Drift bounds for compact deck rules · Step 1810

**Swap two forward is infeasible with a shared 27-site non-adjacent bank in both reset tiers. Pure advance is also infeasible with a common reset and any 27-site bank, including adjacent sites.** No readable Eye text appeared.

## Bounds and validation

After reading at site \(r\), a card at \(p\) moves to \(p-1+\delta\) modulo 83. Excluding \(p=r\) gives the unread increments. Sum one increment per clock, or sum \(h\) nonzero increments for \(h\) disturbances. The path tables apply the first emitted-card move, bar readers next to the endpoints and test whether the focal card can or must occupy the final site. Across a shared prefix, both branches must trace back to the same card coordinate.

| Local rule | Unread drift per clock, relative to pure advance |
| --- | --- |
| Swap two forward | −2 or 0 |
| Insert two forward | −1 or 0 |
| Reverse five | −4, −2, 0 or +4 |
| Insert three back | 0 or +1. The actual card advances one site or stays. |
| 17 additional swaps and 60 three-cycles | Rule-specific increments between −6 and +6. |

Reflection covered 82 residues after one unread update and all 83 after two. It was dropped. Each open rule passed a known-key round trip and 30 practice decks, totaling 209,692,860 card steps. Step 1807’s E3 20/102 and E1 66 / W1 67 proofs replayed from receipts, and 104 sampled native decisions matched exhaustive search. [Replay](../results/driftrule_1810_20261126/STAGE0.json) · [Per-rule bounds and audits](../results/driftrule_1810_20261126/STAGE1.json)

## Frozen checker and controls

The SAT checker shares one 27-site bank. Tier A allows independent starts and naming. Tier B shares both and merges common prefixes. All 648 toy checks matched the brute-force oracle for their model. The Tier B relaxation admitted 55 physical negatives. All 3,240 full-size true-rule checks capped without rejecting a plant. The three-rule pilot selected 0.16 CPU seconds, the shortest of three caps tied at 16 rejections. [Checker audit](../results/driftrule_1810_20261126/STAGE2.json) · [Budget pilot](../results/driftrule_1810_20261126/QUICK.json)

Four audited public books supplied fresh controls. Swap two forward alone qualified, with **10/10** W4 and **10/10** pure-advance rejections in every language and tier. The other 80 rules returned four rejections across 6,400 off-rule checks. Of all 9,720 decisions, 84 proved infeasible, eight were feasible projections and 9,628 capped. No fresh true-rule check rejected a plant. [Source audit](../results/driftrule_1810_20261126/SOURCES_FINAL.json) · [Freeze](../results/driftrule_1810_20261126/FREEZE.json) · [Power panel](../results/driftrule_1810_20261126/STAGE3.json)

Allowing reader adjacency under pure advance qualified only Tier B. It rejected **10/10 W4** controls in each language at one CPU second per check. Tier A capped on all 20 W4 controls. Neither tier rejected a matched pure-advance plant. [Adjacency premise](../results/driftrule_1810_20261126/STAGE0.json)

## Eye checks and closeout

| Rule and tier | Verdict and core |
| --- | --- |
| Swap two forward, A and B | **INFEASIBLE.** The repeated glyph at E1 **42 and 45** is a minimum two-position core. |
| Pure advance with adjacency, B | **INFEASIBLE.** 35 certified positions. The proof search established a global lower bound of 30 and reached its 75 CPU-second minimization cap. |

After emitting at site \(r\), swap two forward places that card at \(r+1\), then \(r\). At the third update its destinations are \(r+1\), \(r-1\) and \(r-3\). The first two neighbor \(r\), and the last requires a read at \(r-2\), which bars \(r-3\) from the bank. Thus the card cannot return after three clocks.

For pure advance, a glyph starting at \(x\) at reset requires bank sites \(x-t\) for each observed clock \(t\), with distinct start sites for distinct glyphs. The 35-position contradiction uses E1 5/22/46/95/96, W1 54/59/68/74/78, E2 33/47/50/55/102, W2 36/61/67/76, E3 27/29/58/77/89/94/112/121, W3 9/71/83/89, E4 43/101, W4 48, E5 106. All positions are one-based after removing the framing glyph. The checks used one file read per qualified rule and tier, three total. Witness export was disabled. [Position-only proofs](../results/driftrule_1810_20261126/STAGE4.json)

The run began at **03:51:47 UTC**. The Eye checks ended after **3,494.7 awake seconds**. Stages 0–4 used **2,999.3 CPU seconds**, including 80.4 for Stage 4. The scratch copy was removed. Three guard files and their ignore rule prevent repeated Eye reads. [Closeout](../results/driftrule_1810_20261126/CLOSE.json) · [Practice reproduction](../results/driftrule_1810_20261126/REPRODUCE.md)

NEXT: Test one-row-at-a-time release in the frequent-move branch on step 1811’s two corrected-site practice decks.
