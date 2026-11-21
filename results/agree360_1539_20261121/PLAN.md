# AGREE360 · Step 1539 frozen plan

This Tier 1 development panel uses synthetic L1249 with 29 cards, the 27 supplied floor readers, and nine messages totalling 1,027 characters. The 360-character crib uses the step 1530 prefixes `34, 36, 42, 35, 48, 43, 41, 41, 40`. The Eye Messages and the owner recovery gate are outside this experiment.

| Root | Source | Source seed | Key seed | Control draw seed |
| --- | --- | ---: | ---: | ---: |
| EN-A | Step 1525 opened English development source PG 79833 | 333247375979791120328322 | 662969944619565822857855 | 153901 |
| EN-B | Step 1525 opened English development source PG 79318 | 931571415792804029104486 | 665026898687695604434229 | 153902 |
| P4 | Step 1530 Finnish P4 at 360, as archived | — | — | 153903 |
| shuffle | EN-A, matched suffix shuffle | 258719939930710400397300 | — | — |

Build both English plants and the shuffle with the frozen step 1530 builder. The opened step 1525 panel inherited the two English sources from step 1493 via step 1498. Copy the exact public bodies from their original local cache and verify their recorded SHA-256. Verify the archived P4 packet, root, answer and E+P output against step 1530. The 391 EN0, 360 P3 and 400 EN0 experimental roots from step 1538 are excluded.

## Stage 0 · 30 awake minutes

Check the three supplied keys on their full eager formulas and verify that the shuffle has the identical prefix root as EN-A, whose supplied key satisfies that common prefix. Show one prefix-preserving legal wrong row is UNSAT with all other true key entries held fixed. Compare the packed CNF exported by the step 1534 procedure with brute-force legal key and text sets on a seven-card toy, seed 153907, using each of Kissat 4.0.4, MapleChrono and Glucose 4.2. Check eager and packed formulas against the brute-force sets filtered by each observed non-fixed toy row. Match each new 29-card export's clause and literal counts to its native eager formula. Push this plan and its run, grading and pinning code before grading.

## Stage 1 · 75 awake minutes

Run unchanged eager E+P with the step 1535 seed 1409, 400-distinct-text cap, launcher arguments, 0.8 s snapshot reserve and no early tail on each fresh English root for 1,200 s. The watchdog polls the two children cooperatively by awake time. Count the archived E+P P4 occurrences if available, otherwise run the same 1,200 s arm. Run each of the three fast backends for 600 s per plant with the step 1534 clause ordering, phases where supported, defaults, text blockers and 400-text cap. Use the PySAT 1.9.dev17 extensions used by step 1534. Keep the first English root and shuffle. The time-budget drop order is P4 in Stage 2, then cut the second English root's fast-backend runs to 300 s when needed.

Replay every admitted certificate on all nine messages and apply unchanged C1 separately per arm. Count every replay-valid certificate occurrence once, including identical occurrences from different solver arms. A (letter, full ordered 29-card permutation) is agreed when at least 75% of all certificates for the root hold it and at least three distinct solvers have a certificate holding it. E+P counts as one solver. Include all letters, including space. Seal the counts, pins and C1 decisions before evaluation.

For each plant compare agreed rows with distinct non-agreed observed pairs sorted by letter and permutation. Draw 200 uniform samples with the same number of pairs as the agreed set, without replacement within each draw, using the Python Random seeds above. Score each draw by its planted-row fraction. Use the 190th ordered fraction as the 95th percentile. Report fractions as undefined if the relevant set is empty, and the control as undefined if a same-size draw is impossible. The power gate opens only if at least one root has at least six agreed rows, at least 90% true, and strictly exceeds its control's 95th percentile.

## Stage 2 · 75 awake minutes, conditional on the power gate

Pin every agreed row for each calibrated E+P miss for up to 1,800 s. Pin the agreed rows for every baseline E+P hit for 600 s as a no-loss check. Apply EN-A's agreed rows to its shuffle for up to 900 s. Use E+P solve assumptions on the existing inverse literals with the original +1 shift. A root-fixed literal is redundant and an excluded cell makes the assumptions UNSAT. Leave every other key entry free. Count full nine-message replays only and verify all pins. Seal C1 choices before character grading. A pick below 1,007 on a plant or any pick on a shuffle is a wrong pick. A silent shuffle means an evaluable run with C1 abstaining. Also report the historical −2.46 four-gram floor diagnostic.

The pipeline is a candidate arm for a sealed fresh bilingual gate at 360 if pinned E+P has a C1 pick of at least 1,007/1,027 on at least two of the three roots, every baseline E+P hit keeps its pick at this threshold under pins, every arm has zero wrong picks, and the shuffle is silent.

## Limits and retained evidence

The total cap is 12,600 measured awake seconds, including closeout. Use two single-threaded children at most, 4 GiB RSS watchdog each and at least 6 GiB free before a launch. Reap both children. Keep local practice roots, answers and replayable pools. After writing receipts, remove this step's exports, solver logs and raw dumps. The scripts are [runner](../../scripts/ag1539_run.py), [solver adapter](../../scripts/ag1539_worker.py) and [grading](../../scripts/ag1539_grade.py).
