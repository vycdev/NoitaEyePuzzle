# Feasible repeat fixtures — step 551

**PASS, synthetic controls only. No readable text appeared or was sought.** Six positive packets satisfy the 541 protected-tail shuffle and independently raise its maximum window score over their count-matched baselines. No Eye input was read, hashed, scored or fitted; these fixtures are engineering controls, not evidence about the Eye messages. The forced-repeat research line remains parked through step 551; no detection threshold, power claim, recovery-gate credit or family claim follows.

Start 2026-10-30 06:58:57 UTC; checkpoints in [CHECKPOINTS.txt](../results/feasible_repeat_fixtures_20261030/CHECKPOINTS.txt). UTC elapsed is charged as awake time on this never-sleeping Mac. The stage checkpoints are 06:59:50, 06:59:50, 07:01:43 and 07:02:52 UTC, with an additional boundary audit at 07:03:16; all are within their stage limits and the three-hour cap. Computation was serial. Nothing was downloaded or installed.

## Counting and cap

A memoized dynamic program counts distinct multiset orders while tracking the last label, the right boundary and remaining counts; labels with identical counts are grouped, with multiplicity accounted for. Both optional fixed boundaries are supported. Before each control comparison, both objects are JSON round-tripped and compared through sorted-key JSON dumps. The expected values were declared in code before execution: brute-force agreement for every four-label count vector of total at most 10, with representative absent/present/equal/distinct boundary cases (12,012 comparisons); and the two-label closed form, 2 for equal positive counts, 1 for counts differing by one, 0 otherwise, with the empty case 1 (400 comparisons). All passed. The groups cover all boundary relationships by label permutation. The first invocation used unavailable `python`; it started no test and was corrected to `python3`.

**541 recount: MATCH.** For counts 37 and 36 with a different protected boundary, the count is exactly 1 of 873,065,282,167,813,104,916 distinct orders. A proposal succeeds with probability 1.1453897210492773e−21; the probability of at least one success in 10,000 independent proposals is 1.1453897210492773e−17. The deliberately infeasible control expected `NULL_CAP` and obtained it on its deterministic 10,000 proposals.

A uniform Fisher–Yates permutation of the individual tail entries assigns each distinct multiset word the same multiplicity, the product of factorials of label counts. If the valid-order count including both boundaries is N and the multinomial is M, **p = N/M** exactly. The requested profile condition is **1,000 N ≥ M**. It implies cap failure at most 0.999^10000 = 4.5173e−5 < 1e−4. The exact less restrictive condition for failure strictly below 1e−4 is p > 1 − 10^(−4/10000), approximately 0.0009206100. This probability presumes independent uniform proposals; it is not a deterministic completion guarantee.

## Positive library

Each packet has lengths [98,102,117,101,136,123,118,119,113], 1,027 entries and 867 post positions. Protected prefixes comprise each declared opening and its fork: lengths [25,25,25,6,10,6,21,21,21]. All packets use labels 0–82 and contain no adjacent doubles. Each positive and its matched baseline have identical per-body histograms and the same protected prefixes; the baseline is a deterministic valid protected-tail shuffle of the positive.

The construction places the same cyclic eight-symbol pattern under two disjoint label names in bodies 0 and 1. At length L it gives a bijection with L−8 repeats, no literal equalities, and a maximum score at least L(L−8). A maximal emitted extension includes this witness and cannot decrease either length or strength. Consequently score-97, score-300 and length-32 cross-body coverage each include at least 2L positions; top-eight is at least the witness score. Exhaustive scanning of each paired baseline yields zero for these raw statistics, so these are proven rises. Exact measured maximum rises are larger, as shown. The listed p is the minimum across all nine bodies; exact numerators and denominators for every body are in [probabilities.json](../results/feasible_repeat_fixtures_20261030/probabilities.json).

| Plant length | Proven minimum top-one rise | Measured top-one rise | Minimum body p |
|---:|---:|---:|---:|
| 32 | 768 | 1,752 | 0.2532613453 |
| 36 | 1,008 | 2,044 | 0.1613547228 |
| 40 | 1,280 | 2,336 | 0.1004085592 |
| 44 | 1,584 | 2,628 | 0.0566642480 |
| 48 | 1,920 | 2,920 | 0.0317240607 |
| 52 | 2,288 | 3,212 | 0.0154532123 |

The scanner implements the 541 maximal-bijection menu, including union coverages, maximum and top-eight strengths, the opportunity-matched same-body subtraction, long/short terms, and the two z-scores using 16 own shuffles with sample standard deviation floored at 1. All six positives and the null completed 16 shuffles per body under the 10,000-proposal cap (1,008 accepted body shuffles total); maximum observed attempts were 210, versus 18 for the null. Full raw and normalized values and per-body attempt counts are retained in each fixture JSON. The baseline and null are deliberately identical, so expected and observed null rise are exactly zero; this is an identity control, not an estimate of false-positive rate. The cyclic construction produces many within-body matches: all six cross-body contrasts are negative, so these are **not** positive controls for that contrast or its z-score.

## Reproduction and limits

The source [count_551.py](../results/feasible_repeat_fixtures_20261030/count_551.py), [build_551.py](../results/feasible_repeat_fixtures_20261030/build_551.py) and [measure_551.cpp](../results/feasible_repeat_fixtures_20261030/measure_551.cpp) are task-owned; none imports step 541 code. The latter definitions were read from the step 541 protocol. Compile with `clang++ -O2 -std=c++17 results/feasible_repeat_fixtures_20261030/measure_551.cpp -o results/feasible_repeat_fixtures_20261030/generated/measure`, then run the Python builder with an empty task-owned output directory argument. A second empty directory regenerated all six fixtures, controls and probability table: **8/8 normalized JSON comparisons passed**. The initial builder had a missing parenthesis and failed at parsing, before any control ran; it was fixed and the complete run passed. These fixtures are deterministic and deliberately artificial; passing them does not establish statistical power on natural or physical packets.
