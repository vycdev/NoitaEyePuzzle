No certified readable text appeared. Assignment correctness and W4 row no-loss pass; the W8/free whole-text pilot certifies 0/4. The required 3/4 pilot gate fails, so 75% recovery remains unestablished and the task stops.

Synthetic data only: no Eye ciphertext was read, hashed or fitted; no 83-card or owner recovery-gate credit. A whole-text projection copies supplied prose and counts only when its physical key certifies.

Stage 0: 200 random seven-card score tables, all 5,040 permutations, five bonuses (0,.25,1,4,16): 1,000 plain/penalised assignment optima plus 1,000 masked optima agree with brute force. Four independent 29-card known-key round trips pass: W8/free × EN/FI, 4,108 characters. Lambda was selected once on saved `w4_en0` and frozen at 0. All 89 used rows previously recovered by exhaustive W4 rounding survive: EN 25/25 and 24/24; FI 21/21 and 19/19. This is row no-loss, not a new plaintext-recovery run.

|Whole-text plant|Warm supplied-letter hits|Final supplied-letter hits|Reader hits|Certificate|
|---|---:|---:|---:|---|
|W8 EN|165/1027|238/1027|998/1027|no|
|W8 FI|133/1027|235/1027|996/1027|no|
|free EN|132/1027|218/1027|999/1027|no|
|free FI|131/1027|198/1027|998/1027|no|

All four whole-text selected projections contain 1,027 supplied characters; projection accuracy is not recovery. All selected keys are legal but fail physical replay. `PILOT.json` records each failed reader/decode/replay condition and first mismatches. `TRUE_ROW_RANKS.json` records every planted letter-row score rank: exact when resolved, otherwise a certified lower bound after 1,000 better permutations. 103/104 nonfixed planted rows rank at least 1001 in the smoother tables, before annealing; the remaining row ranks 11. Exact per-entry column ranks are retained. Ten seven-card brute-force rank checks validate the diagnostic. No diagnosis changes the solver.

|75% law|English|Finnish|Shuffled-text null|
|---|---|---|---|
|W8|not run: pilot stop|not run: pilot stop|not run: pilot stop|
|free|not run: pilot stop|not run: pilot stop|not run: pilot stop|

Stage 2 narrow-law controls and optional Stage 3 W4 50% cases: not run because the Stage 1 stop rule applies.

The smoother, LM, evaluator, mutation rates, conjugation moves and annealing schedule remain 1283/1321. Only rounding and random-row proposals widen. Assignment maximises the sum of log marginal entries plus lambda per fixed point, with exact forbidden-edge no-repeat constraints. W8 uses the frozen doubling path until support ≤8; every assignment is exact, but this is not an exact optimiser over a hard support cap. Free rounding uses the unrestricted assignment at lambda 0. Failures are bounded solver failures, not family exclusions.

|Date|Step|Solver/family tracked row|Known letters needed|Budget/result|
|---|---|---|---|---|
|2026-11-16|1325|1283 smoother + assignment rounding + annealer; W8/free, unknown names, 29 cards/A27|not established at 75%; full text supplied in pilot|1200s core budget; outer max1203.8s; 0/4 pilot certificates; no new qualifying free-move row|

Sources: unused alias-checked public Wikisource narratives, with the unchanged 1321 generator geometry; reservation checks cover 1,660 prior metadata records including 1298/1313/1315/1319/1321. Gutenberg HTTP503 failures were preserved before the public-source fallback. The broken shared Python link was bypassed with a task-local pinned Python3.12.16 runtime, reusing existing NumPy2.5.4/SciPy1.18.1; no global or shared-environment edits. See ENVIRONMENT.json, RESERVATIONS_pilot.json, STAGE0.json, PILOT.json, TRUE_ROW_RANKS.json, AUDIT.json and BULK_MANIFEST.json.

Start 2026-11-16 16:08:30 UTC; initial free disk 46.92 GiB; no launch below 6 GiB. At most two numerical workers, background priority; timed native children reaped. CLOSE.json records final elapsed time and disk. All new writes are task-owned; historical records and lane-1 shared ledgers remain unchanged.
Budget audit: solver-core clocks were 1197.1–1197.7s; observed launch-to-reap times were 1199.2–1203.8s. The two free wrappers exceeded 1200s by 3.8s including imports/scheduling. All selected candidates were found earlier; all fail replay and earn no recovery credit. See BUDGET_AUDIT.json.

NEXT: Test move-density-matched smoother priors on fresh W8 whole-text plants, with card names supplied.
