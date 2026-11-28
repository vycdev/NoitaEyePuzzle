# Step 2001 · Tier 1 handoff

The new solver recovered every character of both Finnish practice decks from the first 36 cells of each message, and all four controls were ruled out. Both English development decks reached the time limit, so the shorter opening tests and the fresh panel stayed gated.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2001 permutation and replay oracle | 1 | A permutation model and symmetry breaks preserve the legal keys and complete plaintext classes. | Exhaustively enumerate both symmetry settings on 16 English and Finnish toys and fix five full-size planted keys and mutations. | **PASS.** 34,532 raw keys, 4,447 after symmetry breaking, 935 classes, five feasible planted keys, and fifteen infeasible mutations. [Oracle](../../results/cpsat_2001_20261128/TOYS.json) |
| 2001 nothing-supplied CP-SAT pilot at 36 cells | 1 | The independent solver can match the baseline at 36 cells and earn a 24-cell comparison. | Give the four archived development decks, the paired 1993 deck and four controls 900 CPU seconds each. | **Gate failed.** Both Finnish decks read all 1,027 characters and replayed all nine messages. The two English decks and the paired 1993 deck capped. All four controls were proved keyless. [Report](../CPSAT_20261128.md) |

| Date | Step | Solver and family | Pattern cells per message | Development and fresh result | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 2001 | cp2001-v1, Separator16, m=16, nothing supplied | 36 | 2/4 exact dev, 0/1 paired, 4/4 controls keyless, fresh gated | 900 CPU s per case, two workers |

[Tracked row](../../results/cpsat_2001_20261128/TRACKED_ROW.json)
