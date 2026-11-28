# The full Eye copy windows are incompatible · Step 2011

**No common advance and space move can satisfy all 18 full windows as literal copies.** Windows 12 and 13 already contradict each other. The checks proved infeasibility under both word limits for a 16-card move and for any move affecting 2–35 cards. The feasible set is empty, so there are no surviving space counts or move sizes. No readable text appeared. [Eye results](../results/windowlegal_2011_20261128/EYE_RESULTS.json)

## The two-window proof

The windows align E4 with E5 one cell later. On the frame-stripped, zero-based clocks, window 12 begins at E4 70 and E5 71. Its first arrow maps glyph **56 to 5**. Window 13 begins one cell later and extends one cell farther. Its last arrow, at E4 98 and E5 99, maps **23 to 5**.

If both full windows are literal copies, the aligned steps apply the same position updates on both decks. This keeps the relabelling constant, since applying the same permutation to both decks keeps the same cards paired at equal positions. The two arrows would give one glyph two distinct preimages. The contradiction holds for any shared space move and either word limit. It uses the endpoints removed by the four-glyph trim. [Checked proof and singleton charts](../results/windowlegal_2011_20261128/CHART_CORE.json)

| Move support | Maximum letters per word | Eye verdict | Proof CPU s | Confirmation and deletion CPU s |
| --- | ---: | --- | ---: | ---: |
| Exactly 16 | 12 (E) | Infeasible at rung 12 | 0.433 | 68.289 |
| Exactly 16 | 16 (F) | Infeasible at rung 12 | 0.435 | 69.078 |
| 2–35 | 12 (E) | Infeasible at rung 12 | 0.601 | 330.182 |
| 2–35 | 16 (F) | Infeasible at rung 12 | 0.600 | 389.211 |

An independent proof check replayed the arrows. Glucose found a physically checked model after deleting either member of the pair in all four arms, so the pair is inclusion-minimal. The join can forbid both whole-copy flags together or guard the cut on all 29 individual aligned-cell ties. [Proof and deletion receipts](../results/windowlegal_2011_20261128/EYE_RESULTS.json) · [Join module](../scripts/wl2011_constraints.py)

## Intake and practice

The published 18 windows gave **365** unique pairs and **269** after trimming four glyphs from each end. The known key reproduced every arrow and all 83 entries of each of the 360 window maps across 20 sheets. Exact enumeration matched all 30 toy model sets, with 11 feasible, 19 infeasible and 65 models in total. [Intake](../results/windowlegal_2011_20261128/STAGE0.json) · [Toy oracle](../results/windowlegal_2011_20261128/TOYS.json)

All four planted models passed physical replay at every rung. With the keys withheld, both variants under each word limit found **0/4** plants satisfiable and proved **0/8** controls infeasible. Practice recorded **1,893.644 CPU s** for size 16 plus two CPU-limit exits without verdicts, and **2,377.464 CPU s** for sizes 2–35. Seven recorded jobs overshot 240 CPU s by at most 1.360 s as a solver call returned. The Eye runs used a process-level timer. The W4 and L1249 controls used the same copy placements and text as their donors. Their glyph repetition signatures differed across laws. The two shuffles preserved every observed glyph and inherited their donors’ outcomes. [Draws](../results/windowlegal_2011_20261128/DRAWS.json) · [Gate and timing](../results/windowlegal_2011_20261128/STAGE2.json)

The failed gates left only exact Eye exclusions eligible. The run produced no implication probes or plant bit reductions. An intake preview printed five raw CSV rows, including the frame, before the freeze. None came from a window. The committed model, masked Eye window file and guarded cut are retained. [Freeze](../results/windowlegal_2011_20261128/FREEZE.json) · [Masked window file](../results/windowlegal_2011_20261128/EYE_WINDOWS.json)
