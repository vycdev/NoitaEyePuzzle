# FULLTEXTLONG · Step 1578

**REGRADE-AGREES.** FI0 yielded readable Finnish practice text with all 1,027 letters recovered. The 360-letter gate still failed at 1 of 4, with two below-threshold picks and four silent shuffles. **The two-day job was accepted at 00:21:55 UTC on November 22.** [Regrade](../results/fulltextlong_1578_20261122/STAGE1.json) · [Runner](../results/fulltextlong_1578_20261122/STAGE4.json)

| Root | C1 correct | First certificate correct / awake seconds | Best certificate correct / awake seconds |
| --- | ---: | ---: | ---: |
| EN0 | 992/1,027 | 998/1,027 at 631.12 | 998/1,027 at 631.12 |
| EN1 | 1,006/1,027 | 862/1,027 at 2,817.71 | 1,006/1,027 at 3,837.21 |
| FI0 | 1,027/1,027 | 1,027/1,027 at 55.22 | 1,027/1,027 at 55.22 |
| FI1 | C1 abstained | 944/1,027 at 658.92 | 944/1,027 at 658.92 |

The threshold is 1,007 letters. All 428 certificates re-encrypt all nine messages with legal keys, which certifies every residual under the frozen rule. Three shuffles proved unsatisfiable. The fourth timed out with an eligible snapshot and zero certificates. The 123-file original output copy, including the eight sealed completion receipts and their referenced pools, was verified before the regrade or new request. [Certificate ledger](../results/fulltextlong_1578_20261122/CERTIFICATES.jsonl) · [Copy manifest](../results/fulltextlong_1578_20261122/COPY.json)

**The residuals do not support a structural remedy.** They cluster at message ends, and 106 of 139 are singleton cells in the 651-class partition. No residual's planted class reaches a supplied letter. EN0 has 35 differences in the last 36 letters of W3 and last 18 of W4, in runs up to 5. Seven lie inside copy windows and have a correct same-class peer. EN1 has 20 differences in the last 24 of W3 and one at the end of E1, with a longest run of 13. FI1's best certificate differs in the last 57 letters across E3, E4, W4 and E5, with a longest run of 15. Its 26 in-window differences preserve the class equalities. W3 has no nominal copy window. The receipt lists each coordinate, both distances, class membership and letter pair. [Residuals](../results/fulltextlong_1578_20261122/STAGE1.json)

Both 43-card frozen clause counts matched step 1568 at 5,612,333 and 5,275,412. The compact source hash matched step 1571. All six planted keys were SAT at 43, 57 and 83 cards, with load peaks of 0.92–1.47 GiB and a maximum total peak of 3.31 GiB. The step started at 23:56:38 UTC on November 21. The initial capacity checks found about 111 GiB of free disk and 32 GiB of RAM, with free-page samples of 3.12 GiB at start and 2.17 GiB when the clock anchor was recorded. [Start](../results/fulltextlong_1578_20261122/START.json) · [Solver controls](../results/fulltextlong_1578_20261122/STAGE0.json)

The pilot passed. The 29-card English certificate arrived in 37.05 seconds, matched all 1,027 supplied letters and replayed all nine messages. Its reset names matched 29/29 and its move rows 24/27. The resumed suffix shuffle proved UNSAT in 70.27 seconds. The restart skipped the finished English unit with an unchanged snapshot. It reaped and restarted the interrupted shuffle and 57-card attempt, recording 15.17 and 53.09 seconds of lost work. Two single-threaded children were the measured maximum. [Pilot](../results/fulltextlong_1578_20261122/STAGE3.json)

| Compact pilot | Load time | Load RSS | Total peak RSS | Search |
| --- | ---: | ---: | ---: | --- |
| 57 Finnish | 17.35 s | 1.07 GiB | 3.37 GiB | 120 s cap |
| 83 Finnish | 19.59 s | 1.41 GiB | 3.67 GiB | 120 s cap |

Worker A is scheduled for 43 English full text on frozen E+P for 10 hours, the 43 Finnish suffix shuffle for 2 hours, then 83 Finnish full text on compact E+P for 30 hours. Worker B is scheduled for compact 57 Finnish for 14 hours and 57 English for 30 hours. The controller allows 48 hours and caps each child at 5 GiB. The first staging attempt needed an absolute-path entry for the already-installed, pinned SAT extension. It was fixed before freezing the pilot. [Plan](../results/fulltextlong_1578_20261122/PLAN.md) · [Staging correction](../results/fulltextlong_1578_20261122/PREPARATION_CORRECTION.json)

The complete old output tree stays in `generated/ft1578/untied1567` for later audits. Its 1.86 GiB consists mostly of repeated language tables. The staged job inputs and evaluator copies total 5.53 MiB and support the runner copy. The pilot snapshots and ledger stay available for resume verification. The searches used synthetic practice data, with no Eye input. [Retention](../results/fulltextlong_1578_20261122/RETENTION.json)

NEXT: Independently grade the two-day job's certificates and caps once the runner finishes.
