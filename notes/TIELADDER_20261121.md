# TIELADDER · Step 1559

**300 letters is the lowest tested rung that supports a sealed blind-tied gate.** Both 330 and 300 were LADDER-KEEPS with 3/4 tied reads and 3/3 untied reads. The ties added zero reads at either rung.

Cells give C1 correct out of 1,027 / first legal certificate in seconds / solver CPU seconds. A termination label means C1 made no pick. A dash means the arm did not run.

| Known | Plant | Trimmed ties | Untied |
| ---: | --- | --- | --- |
| 360 (1554) | EN0 | 1026 / 125.6 / 321.0 | — |
| 360 (1554) | EN1 | capped / — / 1136.5 | — |
| 360 (1554) | FI1 | 1026 / 47.6 / 235.5 | — |
| 360 (1554) | FI0 | 1019 / 160.1 / 369.6 | — |
| 330 | EN0 | 1026 / 259.5 / 380.7 | 1026 / 389.7 / 558.1 |
| 330 | EN1 | capped / — / 1149.7 | — |
| 330 | FI1 | 1026 / 111.9 / 812.0 | 1026 / 106.0 / 811.6 |
| 330 | FI0 | 1024 / 118.3 / 339.5 | 1018 / 132.4 / 953.1 |
| 300 | EN0 | 1026 / 165.2 / 366.4 | 1026 / 176.2 / 371.5 |
| 300 | EN1 | — | — |
| 300 | FI1 | 1026 / 61.1 / 1162.8 | 1022 / 360.8 / 1161.8 |
| 300 | FI0 | 1018 / 632.2 / 1134.6 | 1017 / 513.2 / 1134.1 |

The concurrent EN0 360/330 pilot gave 1026 / 207.6 / 353.0 and 1026 / 259.5 / 380.7, respectively. The 360 prerequisite was met. [Pilot](../results/tieladder_1559_20261121/STAGE1.json)

C1 made **0 wrong picks** across the new runs. Each selected plant witness independently replayed all nine messages with a legal key. Replaying the planted key certified the residual letters. EN1 at 330 ended CAPPED and counted as a miss. The EN0 shuffle at 300 ended UNSAT with 0 certificates and C1 silent. It used EN0's original 360-preserving suffix permutation and its own ties. [Run timings, conflicts and equivalence receipts](../results/tieladder_1559_20261121/SUMMARY.json)

EN0's two 330 arms had different concurrent partners. Both Finnish 330 pairs and all three 300 pairs shared their plant and launch window. At 300, ties cut FI1's first-certificate time from 361 to 61 seconds and raised FI0's from 513 to 632 seconds. The comparison used already opened synthetic plants and earns zero owner-gate credit. The one wrong EN1 tie remains evidence that the trim can reject a true key. [Concurrency audit](../results/tieladder_1559_20261121/PAIRING_AUDIT.json)

| Supplied | Per-message prefix lengths | Implied EN0 / EN1 / FI1 / FI0 |
| ---: | --- | --- |
| 360 | 34, 36, 42, 35, 48, 43, 41, 41, 40 | 4 / 8 / 5 / 5 |
| 330 | 31, 33, 38, 32, 44, 40, 38, 38, 36 | 2 / 2 / 2 / 1 |
| 300 | 28, 30, 35, 29, 40, 36, 35, 34, 33 | 2 / 2 / 2 / 2 |

All 24 planted-key checks matched expectations, including EN1 UNSAT with ties at all three rungs. EN0 passed an independent nine-message round trip. The four 360 ordered clause and phase hashes matched the original-input rebuilds and the archived inventories matched exactly. The 1554 snapshots recorded inventories and snapshot hashes, so the ordered reference hashes were reconstructed. Tie bytes were identical across rungs. [Precheck](../results/tieladder_1559_20261121/STAGE0.json) · [Pins](../results/tieladder_1559_20261121/PINS.json) · [Per-message implied letters](../results/tieladder_1559_20261121/INPUTS.json)

The run began at 12:51:36 UTC with 125.5 GiB available. Closeout began at 8,149 awake seconds. The 370.4 MiB retained under `generated/tl1559` includes pinned inputs and compact certificate pools for repeatable grading. Initial filename discovery was broader than the exact-path rule. Subsequent file-content reads used named inputs. [Retention](../results/tieladder_1559_20261121/RETENTION.json)

NEXT: Freeze a 300-letter blind-tied comparison on four new synthetic plants and matched shuffles, with exact re-encryption and the 98% recovery criterion.
