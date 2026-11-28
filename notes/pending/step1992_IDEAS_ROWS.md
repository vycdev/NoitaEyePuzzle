# Step 1992 · Tier 1 handoff

The new opening-pair checks preserved every valid key in the exhaustive tests and reproduced the archived 18- and 24-cell practice reads. At 12 cells, both practice decks and all four controls spent their full budgets without finding a key, so the fresh trial was gated.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1992 exact opening-pair pruning | 1 | Two opening cells can rule out incompatible reset positions without losing a legal key. | Apply same-message pairs at the root and after branching. Compare with exhaustive K0/K2/K5 toy enumeration and the archived K18/K24 sets. | **PASS.** All 204 checks on 36 toys matched. All four archived deck results reproduced exact witness hashes and replay classes. [Oracle](../../results/spaces12_1992_20261128/ORACLE.json) |
| 1992 spaces-only K12 read | 1 | Opening pairs make a 12-cell read feasible with the move supplied. | Run the frozen reader on English and Finnish practice decks and their W4 and post-fork shuffle controls, with 1,200 CPU s each. | **UNKNOWN at the cap.** 0/2 practice reads and zero keys in 4/4 capped controls. English rose from 41,409 to 56,344 nodes and left 47 rather than 48 space sites. Finnish rose from 46,146 to 56,196 nodes and left 83 sites in both runs. Fresh cases and wrong-guess pricing were gated. [Report](../SPACES12_20261128.md) |

| Date | Step | Solver and model | Key supply | Crib | Development and fresh results | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1992 | cc1992-v1, Separator16 | Space move supplied | Spaces only, 12 cells per message and 39 distinct tree cells | Development 0/2 at cap, four control caps with zero keys, fresh gated with 0 cases run | 1,200 CPU s per case, two workers. [Tracked row](../../results/spaces12_1992_20261128/TRACKED_ROW.json) |
