# Step 1488 · TYPEPROBE38

Readable synthetic text appeared, but the unchanged engine and the engine given every letter's true move type each passed zero of four cases. Supplying only the types of letters missing from the known prefixes also passed zero of four, so the answer-free probe stayed closed.

| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |
| --- | --- | ---: | --- | --- | --- | --- |
| 2026-11-20 | 1488 | 1 | Add L1249 type assumptions for 29 cards with supplied floor readers and 3/8 known, then test exact key sets and archived replay. | CORRECTNESS PASS. Eighteen archived message replays, supplied key SAT, legal wrong row UNSAT, and 440 keys across all 216 toy type assignments matched brute force. | Two workers and 4 GiB watchdog per child. | [Stage 0](../../results/typeprobe38_1488_20261120/STAGE0.json) |
| 2026-11-20 | 1488 | 1 | Require at least two extra 98% C1 returns with all true types supplied on four 3/8 practice cases. | NOTHING for C1 gains. Baseline 0/4 and oracle 0/4. EN_a oracle best 1,011/1,027 with exact replay and C1 abstention. Two oracle children hit the memory watchdog. Probe, broader panel and fresh gate stayed closed. | 600 awake seconds and 400 texts per case and arm. | [Stage 1](../../results/typeprobe38_1488_20261120/STAGE1.json) |
| 2026-11-20 | 1488 | 1 | Supply only the true types of letters absent from each known prefix, with C1 unchanged. | NOTHING for C1 gains. 0/4. Best legal EN_a candidate 1,018/1,027, opened fi1 1,002/1,027. Absent type counts were 4, 9, 4 and 6. | Same 600-second and 400-text caps. | [Absent types](../../results/typeprobe38_1488_20261120/ABSENT.json) |
