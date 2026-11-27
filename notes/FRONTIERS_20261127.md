# Incremental W4 move frontiers · Step 1930

**The frozen reader recovered readable English on EN1-600 without a supplied deck or moves.** It recovered 1,012/1,027 letters and replayed all nine messages exactly in 353.401 CPU seconds. The reopened Finnish panel read 0/4.

Intake began at 13:51:18 UTC. The frozen v1 digests matched, FA-480 replayed nine messages, and the English reset-and-move-support oracle read 1,022/1,027 in 20.660 CPU seconds. [Intake](../results/frontiers_1930_20261127/STAGE0.json)

## Finnish transfer and matched controls

All eight v1 runs stopped in their prefix menus. Backbone, frontier and finish each took zero CPU seconds. The rebuilt 1902 menus matched their archived hashes and each pair shared a menu. [Transfer receipts](../results/frontiers_1930_20261127/STAGE1.json) · [Frozen panel receipts](../results/frontiers_1930_20261127/STAGE3.json)

| Case | v1 result | v1 CPU s | v2 result | v2 CPU s |
| --- | --- | ---: | --- | ---: |
| S1 | Capped at prefix menus | 1,031.605 | Capped at prefix menus | 1,093.280 |
| S2 | Keyless at prefix menus | 95.853 | Keyless at prefix menus | 91.789 |
| S3 | Keyless at prefix menus | 2.041 | Keyless at prefix menus | 1.994 |
| S4 | Keyless at prefix menus | 32.470 | Keyless at prefix menus | 31.841 |
| S1-shuffle | Keyless at prefix menus | 41.656 | Keyless at prefix menus | 41.642 |
| S2-shuffle | Keyless at prefix menus | 33.731 | Keyless at prefix menus | 34.160 |
| S3-shuffle | Keyless at prefix menus | 2.053 | Keyless at prefix menus | 1.997 |
| S4-shuffle | Keyless at prefix menus | 23.133 | Keyless at prefix menus | 23.230 |
| EN-shuffle-600 | — | — | Keyless at prefix menus | 11.783 |

The d=2, 4, 6 cutoffs dropped the first rows in these orders. S1–S3 used 1, 2, 5, 6, 16, 22. S4 used 1, 5, 16, 22, 23, 25. All S2 cutoffs dropped its replay-critical 1902 row 2. S1's row 3, S3's held row 15 and S4's missing row 6 and held row 2 stayed active.

Some inherited 300-second prefix sublimits overshot between SAT batches, up to 429.270 CPU seconds. Each case stayed within 1,500 CPU seconds.

The public source recipe confirms two withheld dropped letters in every S2 prefix and one in every S3 prefix. These cutoffs exclude their planted prefixes even with complete move menus. [Opened source audit](../results/frontiers_1930_20261127/PREFIX_REPLAY_OBSTRUCTIONS.json)

## Cached frontier gate

The two row 9 bindings took row 21 from 14,029,629 candidates to 2,167 and 4. Both cleared the 100-fold threshold of 140,296. Row 23 retained 16,725,746 on both branches after row 9. [Both branch counts](../results/frontiers_1930_20261127/ROW9_PROBE.json)

All 36 toys matched exhaustive enumeration across 10,782 tuples, including late anchors for rows with no supplied letters. All 15 planted-move membership checks passed. [Toys](../results/frontiers_1930_20261127/TOYS.json) · [Planted branch audit](../results/frontiers_1930_20261127/ORACLE_PATH.json)

The recovered-backbone diagnostic read 1,012/1,027 in 324.100 CPU seconds. On its deepest path, row 21 fell to 326 after binding row 16. Row 23 fell to 5,326 after binding row 21. [Per-binding trace](../results/frontiers_1930_20261127/EN_DIAGNOSTIC_SEALED.json)

FA-480 and FB-480 recovered 1,026 and 1,020 of 1,027 letters with exact replay in 56.872 and 399.905 CPU seconds. [FA-480](../results/frontiers_1930_20261127/CONTROL_FA-480.json) · [FB-480](../results/frontiers_1930_20261127/CONTROL_FB-480.json)

Source preparation overlapped transfer. Validation followed it, and protocol commit `7bd0ba818f96` reached origin before the frozen panel began. The panel finished at 15:07:51 UTC. [Independent replay and shuffle checks](../results/frontiers_1930_20261127/REPLAY_AUDIT.json)

Kept 311.0 MiB, including the binary, restored menus, move caches and English branch trace for replay. These synthetic results earn zero owner-gate credit. [Retention](../results/frontiers_1930_20261127/RETENTION.json)

| Date · Step | Solver and supply | Tracked result | Budget |
| --- | --- | --- | --- |
| 2026-11-27 · 1930 opened | ff1926-v1 and ff1930-v2, sites plus crib/copy letters | English 600 1/1. Finnish 480 0/4 with 4/4 shuffles keyless. | 1,500 CPU s/case. English diagnostic 600 CPU s. |

NEXT: Test a prefix search that releases the missing low-frequency move rows while allowing their withheld occurrences, on the four opened Finnish 480 decks.
