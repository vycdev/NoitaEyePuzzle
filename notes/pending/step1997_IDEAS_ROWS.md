# Step 1997 · Tier 1 handoff

Changing the order of the space decisions recovered the English and Finnish practice messages with different search methods. The selected method stayed too slow, so the fresh check and the trial that would rotate through unknown sites did not run.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1997 exact search-order oracle | 1 | Changing branch order preserves legal keys and replay classes. | Compare exhaustive limited-discrepancy and randomized restart runs with the archived reader, including runs with a forced space site. | **PASS.** All 204 archived cases and 109 forced-site cases matched. Seed zero with restarts disabled reproduced every baseline node count and witness stream. [Oracle](../../results/spaceorder_1997_20261128/ORACLE.json) |
| 1997 supplied-site search order at 12 cells | 1 | Revisiting both sides of early space decisions makes a supplied-site read fast enough to continue. | Give each order 600 CPU seconds on English and Finnish with the move and site supplied. Pick by reads and then summed time. | **Gate failed.** Limited discrepancy read English in 194.29 CPU s and Luby read Finnish in 428.54 CPU s. Both keys replayed all nine messages. The selected limited-discrepancy method missed the 52.31-second English threshold and capped on Finnish. Fresh cases, controls, wrong-site probes and site rotation stayed gated. [Report](../SPACEORDER_20261128.md) |

| Date | Step | Solver and version | Key supply | Crib | Development and fresh result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1997 | so1997-v1, Separator16, limited discrepancy and Luby restarts | Space move and space site supplied. Site-withheld run gated | Spaces only, 12 cells per message and 39 distinct cells | 1/2 exact per option. Fresh gated at zero cases | 600 CPU seconds per dev run, two workers. [Tracked row](../../results/spaceorder_1997_20261128/TRACKED_ROW.json) |
