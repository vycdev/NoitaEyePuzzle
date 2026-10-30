# Step 373 pending Tier 1 rows

| Tier | Experiment | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Fresh corrected three-reset-body Cycle3 CNF scaling replication | N16 4/4 SAT, N20 3/4 SAT and N24 2/4 SAT; remaining cases search UNKNOWN under 600 s native / 660 s worker caps. | [Report](../CYCLE3_THREE_BODY_SCALING_REPLICATION_20261030.md) |
| 1 | Finite N4/A2 projection and controller audit | 600/600 supplied keys, all 256 SAT/empty statuses and complete physical/CNF projected sets agree; production status and corruption rehearsals pass. | [Receipts](../../results/cycle3_three_body_scaling_replication_20261030/) |

The corrected three-body experiment reproduced successful searches at all three tested sizes, with three searches reaching the time limit. The small finite model and independent replay checks passed, but four cases per size cannot establish a precise scaling boundary or authorize an Eye run.
