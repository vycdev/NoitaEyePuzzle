# Step 1302 pending rows

The frozen basin test does not support alternating whole-text naming and move completion from the 1299 near-misses: none of the tested naming levels contracts on all three plants, and the severe move level fails. The 42 synthetic probes yield 0 legal all-nine-message replays; dev and fresh recovery at 59/83 cards were not admitted, and no new readable text or Eye result appeared.

|Date / tier / step|Hypothesis and expected observation|Test and result|
|---|---|---|
|2026-11-11 / Tier 1 / 1302 / TCALT|Alternating exact naming and legal move completion can improve both components near the joint annealer outputs; at least one severe-error half should contract, or both reachable mild-error halves should.|NO_CONTRACTION under frozen rule: 24 naming probes at k=2/5/10/20 wrong moves; 18 move probes at j=5/15/30 wrong names; 0/42 legal replays; SAT/UNSAT/CAPPED=0/6/12. Stage2 dev and Stage3 fresh59/83 not run; capped completion UNKNOWN, no model exclusion or owner-gate credit. [Report](../TCALT_20261111.md).|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1302|Exact naming + pinned1256 move-completion basin pilot|L1249/A27/nine resets, p59|1,027 supplied; joint59 and fresh83 untested; tracked83 number unchanged|20s naming /300s move call, two workers; conditional2400s joint budget unused|

NEXT: Test short-prefix continuation for joint naming and move recovery on fresh 59-card L1249 plants.
