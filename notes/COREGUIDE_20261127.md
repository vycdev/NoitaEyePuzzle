# Failed-assumption widening for W4 · Step 1914

**EN1-600 missed.** It widened both rows with missing replay-equivalent moves and reached the CPU cap in round 3 without a key. The matched shuffle capped in round 5, leaving its key existence unresolved. The archived FA-480 control reproduced a readable 1,025/1,027 letters with exact replay.

| Practice deck | Supplied letters | Result | Rounds | Rows released by round | Solver CPU s |
| --- | ---: | --- | ---: | --- | ---: |
| EN1 | 600 | Capped | 3 | 1: 16, 25, 2, 15 / 2: 23, 9, 21, 6 | 2,000.01 |
| Matched EN1 shuffle | 600 | Capped | 5 | 1: 2, 15, 6, 1 / 2: 23, 16, 25, 9 / 3: 21, 10, 22, 5 / 4: 12, 20, 3, 13 | 2,000.00 |
| FA, FB, matched Finnish shuffle | 360 | Gated by EN1 miss | 0 | — | 0 |
| FA | 480 | Archived W2 read reproduced | — | W2 widened rows 1, 2 | 28.74 |

Every row could take any legal W4 move, with an assumption literal enforcing its original list. After each refutation CaDiCaL checked whether it could drop each failed assumption, spending up to 60 CPU seconds on the deletion pass. A timed-out check kept its row in the core. It released at most four core rows, ranking by distinct originally supplied glyph pairs with row-index ties. Legal keys had to replay all nine messages. A read required at least 98% correct letters, with exact replay certifying all differences. The synthetic packets and menus matched their archived digests. The updated freeze corrected a menu file parser and reached origin before the first full-size solver search. [Intake](../results/coreguide_1914_20261127/cg1914_INPUTS.json) · [Freeze](../results/coreguide_1914_20261127/cg1914_FREEZE_PUSHED.json)

The loop agreed with exhaustive search on **50 small decks**, including 10 unrestricted keyless decks and cases that needed two and three jointly widened rows. It checked all 78 rounds and 42 deletion decisions. The EN1 pilot finished in 83.63 CPU seconds with 1,069 conflicts, averaging 12.78 per CPU second. Its first core shrank from 27 to 23. Round 2 retained all 23 after the bounded pass. Round 3 spent 1,561.39 CPU seconds on 197,879 conflicts and left key existence unresolved. The shuffle released 16 rows across 5 rounds. Its completed core sizes before and after deletion were 27→20, 23→23, 19→19, 15→15. It recorded 989,386 conflicts. [Exhaustive checks](../results/coreguide_1914_20261127/cg1914_TOYS.json) · [Per-round decisions](../results/coreguide_1914_20261127/cg1914_DECISIONS.json)

The post-decision audit matched the archived EN1 result. The original lists missed rows 21, 25. The loop released row 25 in round 1 and row 21 in round 2. The other 6 released rows already had an individually replay-equivalent move, giving 2/8 precision against the planted schedule. At 360 letters, the arm A lists missed 16 FA and 16 FB rows. The archived broader unions missed 15 and 13. Neither 360-letter deck had a release round under the gate. [Post-decision row audit](../results/coreguide_1914_20261127/cg1914_ORACLE.json)

The run started at 09:33:53 UTC and used 4,607.64 awake seconds and 4,116.08 measured CPU seconds through audit. The frozen solver and compact receipts are committed. The 27.9 MiB retained locally includes the copied packets and menus, native timing library and round logs. The freeze records the build command and archive digests. All decisions used synthetic practice decks and earned zero owner-gate credit. [Timing](../results/coreguide_1914_20261127/cg1914_STAGE4.json) · [Retention](../results/coreguide_1914_20261127/cg1914_RETENTION.json)

| UTC date | Step and solver | Supplied letters and result | Budget |
| --- | --- | --- | --- |
| 2026-11-27 | 1914, opened · cg1914-v1.1 / CaDiCaL 1.9.5 | EN1 600, 0/1 reads. 360 gated. Three-of-four floor unestablished for this solver. | 2,000 solver CPU s per deck, 60 s per deletion pass. [Tracked number](../results/coreguide_1914_20261127/cg1914_TRACKED_ROW.json) |

NEXT: Rebuild the W4 replay formula after each release with sparse frames for held rows, then test whether the core-selected EN1 rows become searchable at the same budget.
