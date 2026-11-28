## Daily summary on November 28, 2026 UTC for step 2031

The supplied-move SAT solver learned short clauses on the English and Finnish practice sheets and reached the cap with zero keys, zero fixed pre-window decisions, and no readable text. Turning off the window and phase rules gave the same recovery outcome, and the failed pilot gate left the remaining plants and wrong-move controls untested.

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2031 correctness / 1 | Explicit deck slots allow replay conflicts that preserve every legal schedule and deck. | Compare complete SAT and literal enumeration on 24 toys in both arms with eight perturbed controls. | **PASS.** 56/56 runs agreed, with 581,040 deck/site candidates, 80 legal solutions, and 1,534 checks of 1,060 learned clauses against legal solutions. [Oracle](../../results/schedsat_2031_20261128/STAGE0.json) |
| 2031 recovery / 1 | Short clauses and hard window and phase rules make the supplied-move schedule tractable. | Freeze two main and two matched ablation runs, each at 600 CPU s. | **P failed.** 0/2 keys with the rules and 0/2 without. Main median/p90 9/17 literals versus step 2022 medians of 155–198 decisions. Main fixed 0/359 English and 0/394 Finnish. All 40,129 replay clauses passed the post-seal truth check. G1, wrong moves and Stage 3 stayed gated. [Report](../SCHEDSAT_20261128.md) |

| Date | Step | Solver | Supplied | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-28 | 2031 | ss2031-v1, CaDiCaL with explicit reset deck and exact replay clauses | Separator16 move, nine practice ciphertext bodies, reset rule and native openings. Main arm also uses 246 repaired copy pairs and hard phase clauses. | 0 | Main EN 0/1, FI 0/1 schedules and decks. Ties and phase off EN 0/1, FI 0/1. No readable text. G1 and controls gated. | 600 CPU s per arm per sheet, 2,405.521 CPU s across four searches, two workers. [Pilot](../../results/schedsat_2031_20261128/STAGE1.json) |
