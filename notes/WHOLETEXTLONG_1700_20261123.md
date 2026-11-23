# Resumable whole-text practice · Step 1700

**Queued for the next available long-job slot.** All four one-worker checks passed. The supplied 43-card English practice text replayed exactly. No new readable text appeared, and the whole-text record remains 43 cards.

| One-worker check | Result |
| --- | --- |
| 43-card English regression | Certified all nine messages and 1,027 letters in 51.38 awake seconds. The key matched all 43 reset names and all 26 used move rows. The only differing row was unused. Resuming skipped the finished case. |
| 57-card Finnish formula | Satisfiable with 1,473 planted move assumptions and zero name assumptions. Independent replay matched all nine messages and 1,027 letters. A separate checkpoint copy restored 13 transport-refinement batches and discarded an incomplete append. |
| 57-card Finnish interruption | Killed the owned worker after 300.77 awake seconds. All 4 completed rounds, cut levels and dropped pins survived. The new worker resumed round 5 and advanced from 190 to 191 limited calls. |
| 57-card Finnish suffix shuffle | The second slot started and reached its three-minute cap. The shuffle remains unresolved. |

The regression used the retained soft table. Step 1694's 183.75-second figure included smoothing. The three staged planted keys each replayed all nine messages. The frozen shuffle kept 899 supplied letters and changed 112 suffix cells. [Input checks](../results/wholetextlong_1700_20261123/STAGE0.json) · [Test receipts](../results/wholetextlong_1700_20261123/STAGE2.json)

The wrapper uses step 1694's ranking, formulas, eight pins and cut levels of 2, 8, 32, 128 and unrestricted. It saves progress every two minutes and checkpoints each widening round. Calls use the archived 240-conflict budget and keep the same solver and its learned clauses. A process restart restores the cuts, pins and transport clauses, then begins native search again within the unfinished round. A certificate must replay all nine messages exactly. Only a contradiction in the unrestricted shuffle formula counts as shuffle UNSAT. [Freeze](../results/wholetextlong_1700_20261123/FREEZE.json)

Worker A gives 57-card Finnish up to 40 hours. Worker B gives the shuffle up to 10 hours and then spends the remainder on 57-card English. One worker runs the same order subject to the overall deadline. The wrapper stops at 46 hours 50 minutes and the runner has a 47-hour cap. A time or memory cap yields an unresolved result. [Queue receipt](../results/wholetextlong_1700_20261123/STAGE3.json)

The step started at 16:16:39 UTC. The final checks used 678.57 worker CPU seconds and the initial test pass used 631.59. The input bundle occupies 5.94 MiB and contains the exact archived source, ranker, soft tables, packets, root domains and planted keys needed for replay and grading. The runner will copy it with the clone. The English worker builds its own soft table with the frozen smoother. The total of this step's ignored files is 6.54 MiB. All work used synthetic practice data and earns zero Eye recovery-gate credit. [Test receipts](../results/wholetextlong_1700_20261123/STAGE2.json) · [Retention](../results/wholetextlong_1700_20261123/STAGE3.json)
