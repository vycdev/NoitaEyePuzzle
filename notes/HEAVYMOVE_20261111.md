W4 passes the 75% known-letter development rung. Whole-text pilot: 4/4 certified; 75% known: 4/4 certified. Readable synthetic practice text appeared. No Eye ciphertext was read, hashed or fitted; no 83-card or owner-gate credit.

The shuffled-text null also certifies, contrary to the no-certificate expectation; its text is unreadable (READABILITY_REVIEW.json).

Pass means at least 1007/1027 correct characters and a legal key independently re-encrypting all nine messages exactly, satisfying every supplied letter. This also certifies every residual difference as ciphertext-equivalent. Counts include supplied characters; invalid projections are not recovered text.

|Unchanged narrow solver, 75% known|Correct /1027|Names /29|Exact moves /27|Pass|
|---|---:|---:|---:|---|
|s1_w4_en0|799|20|7|no|
|s1_w4_fi0|815|19|5|no|
|s1_l_en|1026|29|25|yes|
|s1_l_fi|1027|29|20|yes|

Narrow plants pass 2/2, versus 0/2 for W4 plants under the narrow solver.

|W4 plant|Whole-text correct / certificate|75% correct / pass|75% names /29|75% exact moves /27|
|---|---|---|---:|---:|
|w4_en0|1027 / yes|1027 / yes|29|25|
|w4_en1|1027 / yes|1019 / yes|29|23|
|w4_fi0|1027 / yes|1026 / yes|29|20|
|w4_fi1|1027 / yes|1027 / yes|29|19|

Whole-text projections are forced to 1027/1027; only the physical certificate counts. Exact vectorized rounding scores all 221,474 W4 moves; no top-K. True moves are marginal maxima in 85/104 nonfixed rows; strict ranks range 1–1513. All used rows have true rank 1 in the whole-text pilot; unused or equivalent moves can differ. Per-letter ranks and warm/final key counts are in LOSS_DIAGNOSIS.json.

Widened narrow-law controls: 2/2 certified, character no-loss 2/2. Shuffled-text null: 1/1 certificates. The null supplies 766 shuffled-text prefix letters, matching the controls. The no-certificate expectation failed, but no readable text appeared; see CONTROL_FREEZE.json and READABILITY_REVIEW.json.

Stage 3: fresh-work 75% checks 2/2; 50% known checks 0/1. Status: TIME_LIMIT. 3 calls unrun: the 12,600-second task cap could not reserve another 1,200-second pair plus closeout. Fresh cases each recover 1027/1027; the 50% case reaches 618/1027 without a certificate. Fresh-work checks were scheduled before lower-prefix checks.

The four W4 keys have 15–19 moves outside L1249; generator rejection 98.9591%, counting the fixed identity row once per key. Sources are unused, alias-checked works excluding 1298/1313/1315/1319 reservations. The original 1283 smoother, LM, evaluator and annealing schedule remain. Only exact W4 rounding and random-row proposals widen; conjugations already preserve support. Letter 0 stays identity; supplied p29 A27 readers are floor(29j/27), as in 1283 (3j applies at 83).

Correctness: seven-card enumeration matches all 407 moves among 7! permutations; 24 independent score/legality maxima agree. Original and W4 known-key round trips pass in both languages; one-hot W4 rounding and saved 1309 75%/rounding replay pass. A card-0 padding bug was fixed before plants. A diagnostic NumPy-boolean JSON repair replayed the same sealed English outputs without rerunning or selecting new candidates.

|Date|Step|Solver and family version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1321|1283 smoother + exact rounding + annealer; W4, names unknown, 29 cards, A27|766/1027 (75%), lowest qualifying tested rung; 4/4 certified|1200s inclusive/call; 2 workers|

Start 2026-11-11 14:19:21 UTC; report 11762.0s charged awake of 12600s. Numerical children timed and reaped; minimum launch disk 119.78 GiB. All writes task-owned and repository-local. Compact receipts and bulk hashes: results/heavymove_1321_20261111/. Bounded failure does not exclude the family.

NEXT: Complete the remaining three W4 50%-known cases with the same frozen 1200-second solver.
