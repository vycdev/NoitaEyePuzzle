# Cross-body repeat fixtures and 541 menu rehearsal — step 561

**MENU_PARTIAL. No readable text appeared or was sought.** All ten statistics completed, and both opportunity-matched contrast statistics detected all six new positives. The dead statistic is `long_fraction`: its normalized score cannot reach 2 on any fixture under the prescribed standard-deviation floor. This is a synthetic engineering rehearsal, not an estimator selection, a power claim, or evidence about the Eyes.

Start 2026-10-30 07:07:41 UTC; measured elapsed is conservatively UTC elapsed on this never-sleeping machine. Stage clocks and checkpoints are in [CHECKPOINTS.txt](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/CHECKPOINTS.txt); the clean rebuild finished at 07:16:48, within every stage cap and the three-hour limit. One worker, no downloads or installations. No Eye input was read, hashed or fitted.

## Construction and proof

For each single pair (0,1), (2,3), (4,5), (6,7), or (1,8), insert a word with L−3 distinct labels followed by repeats of its first three labels; use a fixed cyclic relabeling by 37 modulo 83 in the other body. The length-16 word has an additional matched eight-character flank because the frozen scanner requires length at least 24; it is not a claim that a length-16 match alone qualifies. The two-pair case uses (0,3) and (5,8), with length 32 in each. Each word has no adjacent doubles or repeated four-character substring; the code checks one literal copy per planted body, boundaries, protected prefixes and per-body counts. Baselines are valid protected-tail shuffles of their corresponding plants.

For witness length n=max(24,L), the cross-body match has at least three repeated occurrences, no literal equalities, and hence score at least 3n. A maximal extension emitted by the scanner contains the witness and cannot reduce length or repeated-occurrence strength; its top-eight sum is at least 3n. Let R be the fixed cross/same opportunity ratio and S the exact same-body top-eight sum of the plant; let B be the exact baseline contrast. Then the rise is at least **3n − R·S − B**. An independent exhaustive bijection scan found no accepted windows at all in every new baseline and no accepted same-body window in every new positive, so S=B=0 for these six cases (12/12 checks). This gives the bounds below, including only one witness for the two-pair case.

| Positive | Bodies | Witness length | Proven minimum contrast rise | Measured rise | Minimum tail acceptance probability |
|---|---|---:|---:|---:|---:|
| cross16 | 0–1 | 24 | 72 | 72 | 0.495499 |
| cross24 | 2–3 | 24 | 72 | 78 | 0.485060 |
| cross32 | 4–5 | 32 | 96 | 99 | 0.317789 |
| cross40 | 6–7 | 40 | 120 | 120 | 0.391585 |
| cross48 | 1–8 | 48 | 144 | 147 | 0.478891 |
| cross_two_pairs | 0–3, 5–8 | 32 | 96 | 594 | 0.319918 |

Bodies are zero-indexed. Exact valid-order numerators and multinomial denominators for each of the nine tails are retained in [fixtures.json](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/fixtures.json); all satisfy 1,000 N ≥ M. The count DP is copied from 551, which established it against 12,012 brute-force and 400 two-label controls. Uniform entry permutations produce each multiset order with equal multiplicity. Baselines and all 16 shuffles per arm completed under 10,000 proposals; maximum observed was 252. The within-body-only control has expected rise ≤0 and observed −587.36; the two identity controls have expected and observed zero rise for every menu entry. The original 541 deliberately infeasible tail is not a feasible rehearsal fixture and was not reclassified.

## Complete menu results

Each cell is **raw rise / z / detection**. Raw rise means positive minus count-matched baseline; for the two already-normalized menu entries it is the difference of their own z-scores. For the other eight, z is the positive packet's statistic minus the mean of its 16 own protected-tail shuffle scores, divided by their sample SD floored at 1. For identity controls the two arms share seeds so both raw and normalized rises are exactly zero. Y means z ≥2. Every packet gets 16 shuffles for each arm. These z values are engineering outputs from deliberately artificial fixtures, not calibrated false-positive probabilities. Each raw statistic and shuffle score is in the receipts; no NaN or cap failure occurred.

| Statistic | cross16 | cross24 | cross32 | cross40 | cross48 | cross_two_pairs | within_only | identity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| coverage97 | 0/0/N | 0/0/N | 66/66/Y | 80/80/Y | 98/98/Y | 132/132/Y | 0/0/N | 0/0/N |
| coverage300 | 0/0/N | 0/0/N | 0/0/N | 0/0/N | 0/0/N | 0/0/N | 0/0/N | 0/0/N |
| coverage32 | 0/0/N | 0/0/N | 66/66/Y | 80/80/Y | 98/98/Y | 132/132/Y | 0/0/N | 0/0/N |
| top1 | 72/72/Y | 78/78/Y | 99/99/Y | 120/120/Y | 147/147/Y | 99/99/Y | 0/0/N | 0/0/N |
| top8 | 72/72/Y | 78/78/Y | 99/99/Y | 120/120/Y | 147/147/Y | 594/594/Y | 0/0/N | 0/0/N |
| cross_same | 72/72/Y | 78/78/Y | 99/99/Y | 120/120/Y | 147/147/Y | 594/594/Y | -587.36/-587.36/N | 0/0/N |
| long_fraction | 0/0/N | 0/0/N | 0/0/N | 1/1/N | 1/1/N | 0/0/N | 0/0/N | 0/0/N |
| long_short | -24/-24/N | -26/-26/N | 0/0/N | 80/80/Y | 98/98/Y | 0/0/N | 0/0/N | 0/0/N |
| top8_z | 72/72/Y | 78/78/Y | 99/99/Y | 120/120/Y | 147/147/Y | 594/594/Y | 0/0/N | 0/0/N |
| top8_z_contrast | 72/72/Y | 78/78/Y | 99/99/Y | 120/120/Y | 147/147/Y | 594/594/Y | -587.36/-587.36/N | 0/0/N |

| Statistic | 551_32 | 551_36 | 551_40 | 551_44 | 551_48 | 551_52 | 551_identity |
|---|---:|---:|---:|---:|---:|---:|---:|
| coverage97 | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 0/0/N |
| coverage300 | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 0/0/N |
| coverage32 | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 146/146/Y | 0/0/N |
| top1 | 1752/1752/Y | 2044/2044/Y | 2336/2336/Y | 2628/2628/Y | 2920/2920/Y | 3212/3212/Y | 0/0/N |
| top8 | 6276/6276/Y | 8120/8120/Y | 10188/10188/Y | 12480/12480/Y | 14996/14996/Y | 17736/17736/Y | 0/0/N |
| cross_same | -33539.11/-33539.11/N | -45478.46/-45478.46/N | -59198.67/-59198.67/N | -74699.74/-74699.74/N | -91981.65/-91981.65/N | -111044.41/-111044.41/N | 0/0/N |
| long_fraction | 1/1/N | 1/1/N | 1/1/N | 1/1/N | 1/1/N | 1/1/N | 0/0/N |
| long_short | 114/114/Y | 110/110/Y | 106/106/Y | 102/102/Y | 98/98/Y | 94/94/Y | 0/0/N |
| top8_z | 6276/6276/Y | 8120/8120/Y | 10188/10188/Y | 12480/12480/Y | 14996/14996/Y | 17736/17736/Y | 0/0/N |
| top8_z_contrast | -33539.11/-33539.11/N | -45478.46/-45478.46/N | -59198.67/-59198.67/N | -74699.74/-74699.74/N | -91981.65/-91981.65/N | -111044.41/-111044.41/N | 0/0/N |

`long_fraction` is always in [0,1]; the mean of its 16 shuffle fractions is also in [0,1], so the numerator is at most 1 and the denominator at least 1. Therefore z≤1 for every possible input under this detection definition. This is an inherent incompatibility of the fraction, the floor, and z≥2. All other entries detect at least one positive; `coverage300` detects the 551 positives but not the new low-strength ones. The 551 cyclic positives have strongly negative cross/same contrasts, as expected from their same-body periodicity.

## Reproduction and controls

[build_561.py](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/build_561.py), [count_561.py](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/count_561.py), and [measure_561.cpp](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/measure_561.cpp) extend the 551 code under new names without importing 541 code. [audit_561.py](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/audit_561.py) independently exhausts the accepted windows for the proof. Compile `measure_561.cpp` with `clang++ -O2 -std=c++17` into the task-local `generated/measure`, then run the builder with an empty output directory, followed by the audit against that directory. A separate empty-directory rebuild matched all 17 JSON outputs after both sides were JSON-round-tripped and compared as sorted-key dumps. The [summary](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/summary.json), [audit](../results/cross_body_repeat_fixtures_menu_rehearsal_20261030/audit.json) and compact fixture records retain the numerical receipts; full regenerated outputs stay ignored.

The first harness run stopped at the identity control because strict JSON comparison distinguishes integer 0 from float 0.0. One fix-and-rerun changed the expected type and paired identity seeds, with a parse-only typo in a new assertion corrected before that rerun executed. The final complete run and rebuild were not regraded. All comparisons in controls use JSON-round-tripped sorted-key dumps with expected values first. No recovery-gate credit, actual-input run, cipher signal or estimator choice follows.
