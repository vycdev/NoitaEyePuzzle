# LOCALREPAIR25B · Step 1518 · November 20, 2026

**Compiled windows gave 0 of 10 certified EN1 neighbours in 120 seconds each.** The 1517 encoding also gave 0 of 10. Compilation removed 28.3% of the median clauses and left 25 of 27 move rows free in every test. Neither arm had a measurable median time to first neighbour. No readable text appeared. [Control results](../results/localrepair25b_1518_20261120/STAGE1.json) · [Resource and formula summary](../results/localrepair25b_1518_20261120/CLOSEOUT.json)

| Step | Law | Readers | Cards | Known | Result | Budgets |
| --- | --- | --- | ---: | --- | --- | --- |
| 1518 | L1249 | From F, withheld | 29 | 2/5, 410 of 1,027 | Compiled 0/10 and 1517 0/10. EN1 pilot gate closed. | 120 awake s per query including cold build, two workers, 4 GiB per child |

The compiler substituted the outside letters before building the formula. Each fixed read placed its ciphertext glyph at a known reader. The compiler propagated those positions through legal move domains, replaced fixed deck bits with constants, and reused wires where transport was forced. It matched the complete brute-force text sets for all 64 queries on sixteen seven-card toys. The 29-card key re-encrypted all nine messages and was SAT with 48 hidden letters open. A legal wrong row that matched all 410 known reads was UNSAT because its arc was excluded by the compiled domains. The supplied-key check went from 1,540,718 to 120,908 clauses. [Correctness](../results/localrepair25b_1518_20261120/STAGE0.json)

EN1's 213 certified texts supplied 7,759 pairs at distance at most 60. Ten existing 1517 windows each covered a pair with 4–53 disagreements. Both arms blocked the seed and searched without the partner key. On these same windows the median formula went from 535,607 to 351,796.5 variables and from 4,195,913 to 3,009,281 clauses. Median cold build time went from 19.06 to 17.41 seconds. The compiled searches reached 23,376–35,166 conflicts in their final snapshots and left 28 of 29 reset slots free after propagation. The old searches recorded 94 conflicts each under their outside-letter assumptions and decision budget. These caps leave the known feasible neighbours unreturned. [Control plan](../results/localrepair25b_1518_20261120/CONTROLS_PLAN.json)

The archived EN1 seeds and pool both topped out at 1,000 of 1,027, with C1 abstaining. The stop rule withheld a repaired EN1 grade, EN0 and Finnish checks, both truth-removed views, and the shuffle retest. The archived 1512 shuffle was silent. There was no fresh panel seal or Eye input use. [Archived grade](../results/localrepair25_1517_20261120/PILOT_GRADE.json)

The run started at 13:26:57 UTC with 26.51 GiB free. A provisional SAT call returned after the query cap, so the same ten pairs were restarted with one watchdog per query. All 20 matched workers were reaped. Peak recorded child RSS was 1.76 GiB. The interrupted provisional legacy worker exited during cleanup without a final RSS sample. Stage 1 ended at 1,796.08 awake seconds. [Retry](../results/localrepair25b_1518_20261120/STAGE1_WATCHDOG_RETRY.json) · [Reproduction](../results/localrepair25b_1518_20261120/REPRODUCE.md)

NEXT: Test exact glyph transport between repeated fixed reads on the same ten EN1 neighbour controls.
