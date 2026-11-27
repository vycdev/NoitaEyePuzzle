# Joint W4 menu search · Step 1896

The joint solver read FA at 480 after the earlier reader missed. Outcome **(a)**. [Pilot decision](../results/jointmenu_1896_20261127/jm1896_STAGE2.json)

## Archive and menu sizes

The awake clock started at 2026-11-27T04:39:57+00:00. The ledger and research-map review found related site-menu and limited-row releases. The previous FA experiment widened rows one at a time. The existing W4 reader capped after 1,494.03 CPU seconds. All 19 regenerated FA-480 starts matched the archived hit counts and losses, and the selected index was 18. 0 proposal files matched the archive byte for byte. The known key recovered and re-encrypted all 1,027 letters across nine messages. [Step 1894](ALTMENU_20261127.md) · [Ledger review](../results/jointmenu_1896_20261127/jm1896_STAGE0_START.json) · [Proposal replay and sizing](../results/jointmenu_1896_20261127/jm1896_FA_MENUS.json)

| Arm | Domain sizes by letter index 0–26 | Product | Evaluator witness |

| A | 1, 454, 349, 375, 1, 454, 1287, 1, 1, 883, 1, 1, 1, 1, 1, 1, 426, 1213, 1, 1, 1, 1, 418, 377, 1, 455, 1 | 1,135,813,639,120,608,480,887,664,810,000 | Exact-text key |
| B | 1, 454, 349, 375, 562, 454, 1287, 904, 828, 883, 1016, 860, 775, 911, 713, 817, 426, 1213, 866, 492, 1088, 1071, 418, 377, 1012, 455, 740 | 63,838,045,299,472,265,750,887,051,733,595,445,633,769,245,093,001,560,131,455,208,652,800,000,000 | Exact-text key |

Arm A releases the original weak rows 1, 2, 3, 5, 6, 9, 16, 17, 22, 23, 25. A row qualifies when it starts at most four originally supplied adjacent pairs with unequal glyphs. Arm B releases all menu rows. The table reports exact-text witnesses the opened evaluator constructed and physically replayed using the planted information. [Membership receipts](../results/jointmenu_1896_20261127/jm1896_FA_MENUS.json)

## Solver checks and freeze

The solver propagates routes between known observations of each glyph and intersects possible glyph positions at the common reset. It then uses incremental CaDiCaL to pick moves, reset positions and unsupplied letters. Known letters and one-hop copies are hard constraints. After each SAT model it physically decodes from the reset, extending any message whose next glyph fails. The early ranking tiers can find a legal candidate. Only full-menu exhaustion can establish keylessness for an arm.

The singleton toy replayed 115 letters. Changing all three toy rows recovered the only legal key. Each single-row check and independent exhaustive replay proved keylessness for the held-row alternatives. The 80 enabled and disabled propagation comparisons on 40 tiny cases agreed with exhaustive replay. [Toy and sizing receipts](../results/jointmenu_1896_20261127/jm1896_STAGE0.json)

The separate 83-card sizing puzzle left 19,108 choices across all 27 rows after prefix propagation. The freeze admitted arm(s) A. Commit `fa60e4bae074` reached origin before the first FA solver call. It pins the solver, deck and mask digests, menu order, weak-row rule, budgets and 1887 Check A. [Freeze](../results/jointmenu_1896_20261127/jm1896_FREEZE.json) · [Origin verification](../results/jointmenu_1896_20261127/jm1896_FREEZE_PUSHED.json)

## Opened results

Letter counts show original, effective and contiguous supply in that order.

| Deck | Letters supplied | Solver result | Correct letters | Solver CPU s |
| --- | --- | --- | --- | --- |
| FA-480 | 480 / 577 / 480 | A Read | 1025/1,027 | A 40.83 |
| shuffle-480 | 480 / 577 / 480 | A Proved keyless within the searched menu | — | A 9.31 |
| FB-480 | 480 / 605 / 509 | A Read | 1020/1,027 | A 145.33 |
| FA-360 | 360 / 457 / 387 | A Proved keyless within the searched menu | — | A 2.46 |
| FB-360 | 360 / 485 / 360 | A Proved keyless within the searched menu | — | A 2.16 |
| EN1-600 | 600 / 668 / 604 | A Proved keyless within the searched menu | — | A 23.51 |

The regenerated 480 shuffle matched step 1887 byte for byte. It preserved the crib, sites, copy windows and glyph counts within each message. It changed 356 glyphs. A proved keyless within the searched menu. [Shuffle audit](../results/jointmenu_1896_20261127/jm1896_STAGE1.json) · [Main runs](../results/jointmenu_1896_20261127/jm1896_STAGE3.json)

Arm A on FA-480 certified 2 differing letters and re-encrypted all 9 messages in independent replay. Prefix propagation left 3,450 row options with a product of 23,952,566,794,071,893,877,900,000 and fixed 83 reset slots. [Solver receipt](../results/jointmenu_1896_20261127/jm1896_FA-480_A.json)

Arm A on shuffle-480 recorded 21 conflicts in its last ranking tier or full-menu solve. The recorded reason was SAT refutation. Prefix propagation left 3,450 row options with a product of 23,952,566,794,071,893,877,900,000 and fixed 83 reset slots. [Solver receipt](../results/jointmenu_1896_20261127/jm1896_shuffle-480_A.json)

Arm A on FB-480 certified 7 differing letters and re-encrypted all 9 messages in independent replay. Prefix propagation left 1,070 row options with a product of 2,017,612,633,061,982,208 and fixed 81 reset slots. [Solver receipt](../results/jointmenu_1896_20261127/jm1896_FB-480_A.json)

Arm A on FA-360 recorded 0 conflicts in its last ranking tier or full-menu solve. The recorded reason was incompatible known-prefix glyph routes. [Solver receipt](../results/jointmenu_1896_20261127/jm1896_FA-360_A.json)

Arm A on FB-360 recorded 0 conflicts in its last ranking tier or full-menu solve. The recorded reason was incompatible known-prefix glyph routes. [Solver receipt](../results/jointmenu_1896_20261127/jm1896_FB-360_A.json)

Arm A on EN1-600 recorded 3,921 conflicts in its last ranking tier or full-menu solve. The recorded reason was SAT refutation. Prefix propagation left 1,035 row options with a product of 6,227,962,104 and fixed 83 reset slots. [Solver receipt](../results/jointmenu_1896_20261127/jm1896_EN1-600_A.json)

The 128-choice tier on FB-480 used 120.55 CPU seconds against its 60-second internal target. The solver checks tier targets between native SAT batches. Each trial remained inside the 1,500-second arm allowance.

## Scope and retention

Total measured task CPU through Stage 4 was 3071.50 seconds. Solver trials used 223.59 CPU seconds. The Stage 4 checkpoint landed at 3266.32 awake seconds. This opened study earns zero owner-gate credit. Only synthetic data was used. [Accounting](../results/jointmenu_1896_20261127/jm1896_STAGE4.json)

The regenerated starts and both union files for FA-480, FB-480 were retained. The ignored `generated/jointmenu_1896/` directory holds 493.1 MiB. Removed 0 bytes after recording the receipts.

| UTC date | Step | Solver and menu | Allocation | Known letters and result | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 | 1896 · OPENED | W4, supplied floor sites, 19-start union, CaDiCaL with exact deck replay | 1887 frozen / 1876 tied EN1 | 480: 2/2 reads · 360: 0/2 reads · 600: 0/1 reads | 1,500 CPU s per arm; 223.59 solver CPU s measured |

NEXT: Test a fresh sealed Finnish W4 panel at the lowest reading rung with the frozen joint solver.
