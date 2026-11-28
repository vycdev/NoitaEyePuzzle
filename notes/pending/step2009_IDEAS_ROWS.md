# Step 2009 · Tier 1 handoff

Zero doubles were 15.24 times as likely with separated readers and a safe space move as with unrestricted readers, and only 1.045 times as likely as with separated readers alone. Both joins read three of four synthetic sheets at 30 pattern cells, and the 1.473× speedup fell short of the gate for trying 24 cells.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2009 zero doubles | 1 | Separated readers and a space card sent outside the bank make zero doubles more common. | Replay fact 79, measure three priors on held-out prose, and exhaust 16 toy key sets. | **Measured.** 1,600/1,600 with both clauses, 1,531/1,600 with separated readers alone, and 105/1,600 unrestricted. All toy keys and replay classes agreed. [Likelihood](../../results/noadjjoin_2009_20261128/LIKELIHOOD.json) |
| 2009 paired join | 1 | Posting those clauses helps the join read shorter patterns. | Compare A and B on four zero-double sheets at 30 cells and check W4 and glyph-shuffle controls. | **NOTHING under the frozen gate.** Both arms read 3/4 exactly up to renaming. Median speedup 1.473× against 1.50×. Four controls proved keyless. The 24-cell and fresh panels stayed closed. [Report](../NOADJJOIN_20261128.md) |

| Date | Step | Solver and version | Known cells | Result | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 2009 | jc1966-v2 seed 0 and nj2009-v1 | 30 pattern cells per message, zero named letters or supplied key components | A 3/4 and B 3/4, all 1,027/1,027 after renaming. B controls 4/4 keyless. | 300 CPU s per trial, two workers. |
| 2026-11-28 | 2009 | jc1966-v2 seed 0 and nj2009-v1 | 24 pattern cells per message | Both arms and fresh panel gated at 30 cells. | 900 CPU s planned per trial, 0 used. [Tracked rows](../../results/noadjjoin_2009_20261128/TRACKED_ROWS.json) |
