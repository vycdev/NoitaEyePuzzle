# Step 2029 pending Tier 1 rows

The Eye messages have no fixed class of glyphs that can mark a normal share of word spaces while honoring the repaired copies and the no-double-space rule. The same check recovered seven of eight dedicated-space practice classes within the size limit and rejected every Separator16 practice sheet.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2029 SPACECLASS pilot | 1 | A fixed space class can distinguish dedicated-space practice from Separator16 practice. | Compare six brute-force toys, eight dedicated-space sheets, eight paired Separator16 sheets and 64 label permutations. | **Gate passed.** Complete toy parity 6/6, 7/8 dedicated classes recovered within 64 solutions, 0/8 Separator16 and 0/64 relabellings feasible. [Pilot](../../results/spaceclass_2029_20261128/STAGE1.json) |
| 2029 SPACECLASS Eye | 1 | A fixed glyph class could mark normal spaces under the 246 repaired aligned pairs. | Enforce no adjacent spaces, at most 20 letters between spaces, aligned roles and 10–25% density. Repeat at 30 letters without the density rule. | **NOTHING for the fixed class at 10–25%.** The main component covers 994/1,027 cells and an internal adjacency excludes it from the class. 72-rule minimal core verified. The relaxed arm has exactly two partitions, one nonempty. No readable text. [Report](../SPACECLASS_20261128.md) |

## Proposed EYE_FACTS entry

**SPACECLASS step 2029 — repaired copies rule out a fixed space-glyph class at 10–25% density.** The 246 repaired aligned pairs force 78 glyphs to share one role. An east1 adjacency rules them out as spaces, leaving at most 33 of 1,027 cells below the 103 required. CP-SAT and complete component enumeration agree. The independently checked 72-rule minimal core uses 70 aligned pairs, one west1 adjacency and the density floor. At 30 letters with no density rule, the empty set and glyph 27 alone are the two solutions. The pilot qualifies 7/8 dedicated-space sheets and rejects 8/8 Separator16 sheets. No readable text appeared. [Report](../SPACECLASS_20261128.md) · [Exact receipt](../../results/spaceclass_2029_20261128/STAGE2.json)
