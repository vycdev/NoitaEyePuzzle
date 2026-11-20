## Step 1522 · LJGRADE31

The 31-card long job found readable Finnish candidates but chose none, and the true branches for the other three practice puzzles hit their time limits.
The 30-card method read the English pilot exactly at 31 cards, but two other practice puzzles produced no legal text under the same settings.

| Step / tier | Hypothesis and expected observation | Test | Result |
| --- | --- | --- | --- |
| 1522-LONG-CHECK / Tier 1 | The frozen branch search preserves legal planted keys, and a legal wrong move row that matches the opening is excluded by the full case. | Hash the finished job and its referenced inputs, verify frozen C1, replay each planted key, and force the keys and a wrong row in their case formulas. | CONTROL PASS · 884 copied files and nine referenced ladder inputs matched. Four planted keys were SAT and reproduced 36 messages. The legal wrong row matched all 449 known reads and was UNSAT. |
| 1522-LONG-C1 / Tier 1 | The 149-branch 31-card search can supply at least three qualifying C1 picks with a silent shuffle. | Grade the full eligible archive, then locate the branch for each opened planted key. | FAIL 0/4 · EN0, EN1 and FI0 had empty pools and their true branches capped. FI1 best 1,019/1,027, 83 legal texts, C1 abstained. Shuffle silent. No true branch was refuted. |
| 1522-TRANSFER-PILOT / Tier 1 | The frozen H59/H14 and pinned E+P pipeline can rescue EN1 at 31 cards. | Run both hybrid streams, pin unanimous non-tail letters, re-solve, and apply C1 to the sealed pool at 449 known reads. | PASS · Both hybrid bests 1,026, all 478 pins correct, 356 pinned texts, exact C1 pick reproduced all nine messages. |
| 1522-TRANSFER-DEV / Tier 1 | The same pipeline can give at least three qualifying picks across the opened 31-card panel with a silent shuffle and zero wrong picks. | Finish EN0, FI0, FI1 and the matched shuffle, seal decisions, and re-solve the EN1 truth-removed view. | FAIL 1/4 · EN1 1,027, EN0/FI0 no legal texts, FI1 best 1,019 with abstention. Both shuffle arms UNSAT. EN1 truth-removed best 1,003, with a 997-letter wrong fallback pick that legally re-encrypted. No fresh gate. |

[Report](../LJGRADE31_20261120.md) · [Receipts](../../results/ljgrade31_1522_20261120/)
