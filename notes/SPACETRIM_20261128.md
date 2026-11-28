# Fixed space classes after window repairs · Step 2030

**The nine Eye messages need at least 31 distinct pair drops, 143 endpoint offsets, or 11 whole-window drops to admit a fixed space class at 10–25% density.** All 18 single-window deletions remain infeasible. The three Eye costs sit inside the Separator16 practice ranges and above the dedicated-space practice ranges. The pilot passed, but the Eye result gated off schedule export. No readable text appeared. [Exact receipts](../results/spacetrim_2030_20261128/STAGE2.json) · [Single-window table](../results/spacetrim_2030_20261128/LEAVE_ONE_WINDOW_OUT.csv)

| Repair objective | Eye minimum | All optimal classes | What the repair removes |
| --- | ---: | ---: | --- |
| A · arbitrary aligned pairs | **31** | 2 | The same 31 pairs across 16 windows. The classes differ only by singleton glyph 27 and mark 117 or 119 cells. |
| B · trim up to six offsets per end, or pay full width | **143** | 3 | Whole windows 1, 3, 4, 5 and 15, plus trims on every other window. The two equally costly trim plans differ at window 6. Each removes 137 distinct pairs. The classes mark 103, 106 or 113 cells. |
| C · whole windows | **11 of 18** | 2 | Windows 1, 3, 4, 5, 7, 8, 9, 10, 12, 15 and 16, releasing 186 distinct pairs. The classes mark 104 or 115 cells. |

The receipt lists every optimal glyph class, its mismatched pairs and the full window actions. The 18 windows supply 281 occurrences of 246 distinct ties. A tie survives while any supporting window retains it. A charges once per distinct pair. B charges per aligned window offset, which corresponds to one cell at each end of the pair. Removing window 1 leaves a 77-glyph component, removing window 15 leaves 74, and the other 16 single removals leave 78. [Pair coordinates and repair plans](../results/spacetrim_2030_20261128/STAGE2.json)

## Practice and exact checks

The step 2029 replay reproduced the 78-glyph component and five singletons, its primary infeasibility verdict, and its 72-rule core. Independent brute force agreed with CP-SAT on all three costs and complete optimal class sets on six toy sheets. The Eye test kept the 20-letter enclosed-run limit and the no-adjacent-space rule. [Replay and toy receipt](../results/spacetrim_2030_20261128/STAGE0.json)

Four dedicated-space sheets extend one to three windows by one to three offsets. The other four insert three wrong interior pairs each. The endpoint tests restore the true intervening pairs before adding the overhang. The primary A gate recovered **6/8** planted classes at the exact minimum within 64 classes. All **8/8** Separator16 A minima exceeded the largest positive minimum of 3. B recovered all four endpoint plants within the planted error count. [Pilot design](../results/spacetrim_2030_20261128/FREEZE.json) · [Pilot scores](../results/spacetrim_2030_20261128/STAGE1.json)

| Sheet arm | A | B | C |
| --- | --- | --- | --- |
| Dedicated-space with injected errors | 1–3 | 1–51 | 1–3 |
| Separator16 | 24–31 | 94–158 | 10–13 |
| Eyes | 31 | 143 | 11 |

## Which fixed partitions survive

Any property preserved by every copied cell must be constant on each tie component. The Eyes can still partition the five singleton glyphs from the large group, allowing at most **six observed classes**. For a cut with at least ten glyphs on each side of the large component, the minimum is **11 pairs** on the Eyes and **10–14** on the eight Separator16 sheets. The Eye witness has sides of 10 and 68 glyphs, with several disconnected fragments on its smaller side. Requiring both sides to stay connected raises the Eye minimum to **14** and the Separator16 range to **11–17**. Every fixed-per-letter control had largest component size **4** and supported a partition with at least ten glyphs per side by grouping its existing components at zero cost. All 984 control pairs stayed within the planted letter or space pools. [Graph cuts and practice controls](../results/spacetrim_2030_20261128/STAGE2.json) · [Connected cuts](../results/spacetrim_2030_20261128/CONNECTED_CUT.json)

The exact claims are conditional on the declared copied positions. The comparison supports using the exclusion for fixed space glyphs under those ties. It supplies no Eye plaintext, puzzle key or recovery-gate credit.

The run started at **19:10:12 UTC**. The recorded computations used **1,141.472 CPU seconds** and reached verification after **2,120.478 awake seconds**. The CPU sum covers the completed passes. The retained **69,486 bytes** are the ignored glyph replay cache and solved-case checkpoints. The initial filename inventory traversed the results tree. Experiment content reads used named inputs. [Closeout](../results/spacetrim_2030_20261128/CLOSEOUT.json) · [Replay instructions](../results/spacetrim_2030_20261128/REPRODUCE.md)
