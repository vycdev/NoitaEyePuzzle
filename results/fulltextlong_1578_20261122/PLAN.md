# FULLTEXTLONG frozen schedule

The practice packets come from step 1568's L1249 generator. They use 27 floor readers, nine Eye-geometry message lengths, 1,027 letters and zero copy clauses. Each full-text unit supplies every letter. The Finnish 43-card control uses step 1568's untouched suffix-shuffle packet and corresponding 899-letter root. Only synthetic inputs are used, with zero recovery-gate credit.

| Worker | Order | Practice packet | Formula | Awake cap |
| --- | ---: | --- | --- | ---: |
| A | 1 | 43 English, full | Frozen E+P | 10 h |
| A | 2 | 43 Finnish, suffix shuffle | Frozen E+P | 2 h |
| A | 3 | 83 Finnish, full | Compact E+P | 30 h |
| B | 1 | 57 Finnish, full | Compact E+P | 14 h |
| B | 2 | 57 English, full | Compact E+P | 30 h |

Use seed 1409 and the existing phase order, native limit slices and 1571 compact transport checks. Stage 0 checks compact at 57 and 83 and keeps compact at both sizes. Each unit stops at the first certified text. Every certificate must exactly re-encrypt all nine messages with a legal key. A whole-text certificate must match all 1,027 supplied letters. After that child is reaped, compare the reset names and move rows with the planted key. Any certificate on the shuffle fails the control. A full-text cap measures reach on that case and budget. A memory stop, load timeout or solver error is recorded separately.

One controller uses up to two direct children from `LONGJOB_WORKERS`, at most one per worker lane. Each solver uses one thread and background quality of service. The controller checks for at least 6 GiB of free disk before each launch and checks the child's RSS on a 0.2-second timer, with a 5 GiB stop. Each cap includes import and formula load. The job has a 48-hour cap. It atomically writes `PROGRESS.json` at state changes and at least every minute, with per-child awake time, CPU time, conflicts and RSS as available. It writes `RESULT.json` at termination. Finished units stay in the ledger. With `--resume`, interrupted units get a new attempt from the beginning with the full original unit cap, subject to the job cap. The new attempt records the previous lost time. A graceful stop records the reaped attempt's measured loss, and abrupt controller loss records the last checkpoint as a lower bound. The lock prevents overlap with an older child that is exiting after controller loss.

## Pilot and request gates

Pilot A runs 29 English full text on frozen E+P for up to 600 seconds, then the pinned 1573 English 29-card suffix shuffle on the same encoder for up to 600 seconds. Pilot B runs 57 Finnish full text and 83 Finnish full text on compact E+P for 120 seconds each. The first invocation stops its own active children after the 29-card null has a snapshot and at least 15 elapsed seconds. The second invocation uses `--resume`. Pass requires a 1,027-letter and all-nine 29-card certificate, zero certificates on the null, both larger units loading and reaching their caps beneath the guard, reaping all started children, and proof that the finished 29-card unit was skipped and the interrupted null restarted with its full budget. The second invocation may also have to restart the 57-card unit. The receipt records sampled thread and worker counts. No long-job request is written unless the pilot passes and the prior job's sealed outputs have been copied and verified.

The controller first checks the code and packet pins in [INPUTS.json](INPUTS.json). The input manifest identifies the subsequently graded answers by the original evaluator hashes. The solver process takes only the selected packet, root domains and its output path and has no evaluator-file access. Full-text and shuffle searches use no language table.
