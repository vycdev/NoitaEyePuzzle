## Step 1532 · LONG31

Readable Finnish practice text appeared, and the frozen solver and restart checks passed. The launcher accepted the 36-hour job and started its first two 31-card searches.

| Step / tier | Hypothesis and expected observation | Test | Result |
| --- | --- | --- | --- |
| 1532-CHECK / Tier 1 | The frozen E+P runner still certifies valid practice keys and rejects legal wrong rows. | Replay the 12 supplied keys and archived FI1 certificate, test three wrong rows and rerun 29-card FI1 for 300 seconds. | CONTROL PASS · 108 supplied-key replays, three UNSAT rows, matching archived hash. FI1 first certificate at 49.1 s, 224 certificates, C1 1,011/1,027 and all nine re-encrypted. |
| 1532-RESUME / Tier 1 | A launcher restart keeps a finished grade and starts an interrupted SAT search from zero. | Run a 180-second FI1 stand-in, interrupt the next owned child and rerun with `--resume`. | CONTROL PASS · 131 certificates, finished record unchanged, interrupted child reaped and restarted in a new attempt. |
| 1532-LONG / Tier 1 | More time at the same settings may resolve the 31-card misses and add uncapped adjacent-card timing pairs. | Submit seven frozen Scale31 cells with a 36-hour launcher cap and two workers. | UNCLEAR · Accepted at 21:58:27 UTC. First two cells observed running. Final grades and timing ratios pending. [Report](../LONG31_20261120.md) |
