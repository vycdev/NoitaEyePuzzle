# READERCORE29 frozen plan

The benchmark gives the exact nine-message text of each W4 29-card development
plant and withholds every reader site during the solve. Only the old synthetic
FI0, FI1, EN0, EN1 and suffix shuffles are eligible. The Stage 0 receipts pin
the existing packet and certificate bytes and the FI0 rotation-fixed formula.
The ranking criterion is exact physical replay on all nine messages and recovery
of the planted reader map up to one common rotation. All 1,027 letters per plant
are supplied. These previously exposed cases earn zero recovery-gate credit.

## Search

Use one arm throughout. The master has a one-hot site choice for each letter, at
most one letter per site, and pins the most frequent letter to zero. Ties use the
lowest letter number. Independent seeded site preferences (1596007) choose the
initial phase. Every injective map modulo rotation is allowed. No family-F order,
answer data or short-return projection table guides the master. The checker is
the same sparse transport and exact short-return formula as step 1594, with
model-validated deferred emissions. Keep one incremental checker warm for each
packet. Assert the proposed reader choices as positive assumptions in descending
frequency, omitting the pinned letter. For UNSAT, extract the failed assumptions
and try deleting choices from least frequent to most frequent. Each deletion
gets at most 1,200 conflicts and 0.25 awake seconds, with a three-second limit on
the pass and the proposal deadline still in force. Keep a smaller core only when
the reduced query returns UNSAT. A master clause negates every choice in the
resulting core. An empty core proves reader-free UNSAT.

A fresh proposal gets 90 awake seconds or 240,000 conflicts, whichever comes
first, under the case and pilot clocks. The checker runs in chunks of at most
1,000 conflicts and a decision cap of the larger of 12,000 and twice the checker
variable count. The master has a 30,000-conflict and 30,000-decision slice.
Unresolved maps are deferred using complete-map blocks in the enumeration
master. Retry directly from the queue after every five fresh maps or when the
master exhausts fresh maps. Drop deferred maps implied impossible by subsequent
proven cores. The retry allowances are 180 seconds or 480,000 conflicts, then 360
seconds or 960,000 conflicts. The master reports unresolved rather than exact
exhaustion if any deferred map remains possible. Deferred maps never contribute
learned clauses. Report every proposal's duration, CPU time, conflicts, and core
sizes, with shrink time and conflicts separately. Count blocks per whole-run
awake minute. A valid certificate must agree with the proposed readers and pass
independent physical encryption and decryption before it is accepted.

## Cases and stop rules

1. Run the reader loop to exhaustion on the step 1594 toys and an extra
   known-identity-rows control. Check each raw and learned core against the
   independent brute-force reader projection and expand each certified map by
   all toy-size-fold rotations.
2. Run FI0 for at most 1,800 awake seconds including build. Apply the power
   check at the first 20 refutations or 600 awake seconds, whichever comes first,
   if the run has not already certified. Include the check cut off by the
   600-second boundary as unresolved. Stop with CORE-CAPS if the median shrunk
   refutation core exceeds 12 letters or the median full-map checker time exceeds
   60 awake seconds. Compute checker time over the completed first attempts,
   including unresolved ones, and exclude shrink time. A missing median cannot
   trigger the guard. Always run FI0's pinned suffix shuffle for up to 600 awake
   seconds with the same loop and the power check disabled.
3. If FI0 certifies, run a 600-second second-map query with its certified map
   blocked and carry over only its proved reader clauses. Then run FI1, EN0 and
   EN1 for up to 1,800 seconds each with the same loop and the FI0-only power
   check disabled. If a panel plant certifies, take the same 600-second second-map
   query. Give each attempted panel plant a 600-second suffix shuffle with the
   old seven-eighths cuts and seeds fixed in FREEZE.json. If time shortens,
   drop EN1 first, then second-map queries, then shuffles beyond FI0's.
   A shuffle certificate, failed replay or refutation of a known-feasible plant
   stops the campaign with a soundness alarm. Any proved different reader map
   gives CORE-AMBIG. Count planted reader maps recovered modulo rotation in
   CORE-READS-`k`of4. An FI0 power stop or cap gives CORE-CAPS and closes the
   panel. Grade only sealed completed certificates against the corresponding
   local synthetic key.

One solver worker with one native thread, worker-local MallocSpaceEfficient=1,
a 4 GiB RSS watchdog and a launch floor of 6 GiB free disk. The controller takes
the macOS awake clock before each stage and checks the global 12,600-second
limit with a 120-second closeout reserve. All worker processes are reaped. Keep
work under the task's generated and result paths. Synthetic practice only.
