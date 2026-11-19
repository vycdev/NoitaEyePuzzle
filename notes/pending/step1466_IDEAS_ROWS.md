# Step 1466 pending Tier 1 rows

The old clause engine ran out of memory on two of the four practice puzzles, and the compact engine recovered readable English and Finnish on all four. Three returns were exact, one differed by a single character under an equivalent key, and the shuffled puzzle was unsatisfiable.

| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |
| --- | ---: | ---: | --- | --- | --- | --- |
| 2026-11-19 | 1466 | 1 | Profile deck transport, routing and learnt clauses on the opened replay and the two stored watchdog cases. | SIGNAL for transport as the memory sink. Spread en0 had 13.41M emitted clauses, 97.5% for transport and routing. SHUFFLED grew from 3.67M to 12.84M with about 21,000 live learnt clauses. | Three 300 s reruns, 4 GiB per child. | [Memory profiles](../../results/clauselean_1466_20261119/STAGE1.json) |
| 2026-11-19 | 1466 | 1 | L1249, 29 cards, names unknown, supplied true readers from F, 7/16 known. Compare the old engine and exact shared two-swap transport under C1. | SIGNAL for synthetic recovery. Old 2/4 with two memory stops. Lean 4/4 at 98% with legal nine-message replay, three exact, 0/1 null returns. Pilot equal-time RSS fell 82.0%. | 1,200 s and 400 texts per arm, 4 GiB per child. | [CLAUSELEAN](../CLAUSELEAN_20261119.md) |
| 2026-11-19 | 1466 | 1 | Re-run the four published LAYOUTDEC memory stops with the compact engine. | SIGNAL for memory headroom. The highest of the four peaks was 1.142 GiB. C1 passed 1/3 plants and abstained on the null. | 1,200 s and 400 texts per arm, 4 GiB per child. | [Cross-check](../../results/clauselean_1466_20261119/CROSSCHECK.json) |
