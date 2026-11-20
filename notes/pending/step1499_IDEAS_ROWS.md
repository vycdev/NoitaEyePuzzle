# Step 1499 · LJFIX31

The watchdog now stops and reaps its own solver child, and the scratch restart kept all four finished branches. The launcher accepted the request at 05:36:46 UTC and the job resumed with all four finished branches still intact, with no readable text at the first verified checkpoint.

| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |
| --- | --- | ---: | --- | --- | --- | --- |
| 2026-11-20 | 1499 | 1 | Preserve the crashed synthetic puzzle checkpoint. | PASS. All 281 files and 78,381,397 bytes matched. | Copy and hash. | [Preservation](../../results/ljfix31_1499_20261120/copy.json) |
| 2026-11-20 | 1499 | 1 | Stop only the owned solver child under both watchdog limits and on shutdown. | PASS. All three children reaped, zero permission errors. | One worker. | [Watchdog](../../results/ljfix31_1499_20261120/watchdog.json) |
| 2026-11-20 | 1499 | 1 | Resume the frozen 31-card search after interrupting a scratch copy. | PASS. Four finished units kept, two crash attempts charged 958 s each, fresh interrupted shard retried with its remaining time. No certificates. | One worker. | [Resume](../../results/ljfix31_1499_20261120/resume.json) |
| 2026-11-20 | 1499 | 1 | Submit the same resume command with the preserved checkpoint. | ACCEPTED 05:36:46 UTC. Running at 05:39:22 UTC with all four completed units intact. | Two workers, 44 h. | [Acceptance](../../results/ljfix31_1499_20261120/acceptance.json) |
