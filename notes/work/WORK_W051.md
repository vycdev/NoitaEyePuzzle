# W051 — Test the two-exception bound for rank-two maps (Codex worker, GPT-6.2 Sol, 2026-12-03 09:20:22–09:32:08 UTC)

## Result

I tested whether one move with at most two zero-fixed inversions could account for each of four registered Eye arrows in the fixed sorted-rank chart.
The best projective maps matched 5–6 distinct pairs per arrow, leaving 16–22 mismatches against a limit of two.
Exhaustive enumeration confirmed all four maxima and all ties, and all 32 synthetic rank-two controls passed.
Each of the four single-move attributions fails in this chart. Other glyph charts and multi-move transports remain open.

## Test as fixed before running

Fixed at 2026-12-03 09:25:40 UTC, before opening the Eye CSV or computing an Eye score. Read `data/derived/trigrams.csv` only for Eye values. Sort the 83 distinct integer trigram values from all nine messages numerically and use their zero-based ranks as the common chart over F83. Use forward, zero-based half-open body slices after skipping CSV index 0. Deduplicate identical ordered pairs, require injectivity, and check the atlas lengths and distinct counts.

| Arrow | Source body | Destination body | Aligned positions | Distinct pairs |
| --- | --- | --- | ---: | ---: |
| P01 | E1 [52,77) | E2 [64,89) | 25 | 22 |
| P03 | W1 [28,56) | E2 [33,61) | 28 | 21 |
| P09 | E4 [67,101) | W4 [70,104) | 34 | 27 |
| P18 | W4 [33,66) | E5 [32,65) | 33 | 27 |

A rank-at-most-two finite-field permutation is a composition of affine permutations and at most two inversions fixing zero. Replace each inversion with the projective inversion, which swaps zero and infinity. As long as the original trajectory has not hit zero before an inversion, the two compositions agree. Before each inversion the finite prefix is a bijection, so at most one original input per inversion can cause the first disagreement. The resulting nonsingular projective map agrees on every other finite input. This is the necessary bound used here. [Gather 2243, I2243-6 and F2243-19/20](../gather/GATHER_2243.md), [Check 2243](../check/CHECK_2243.md), [Ding, Corollary 9](https://arxiv.org/abs/2103.09064).

The menu is four separate per-arrow maximizations in one fixed chart and direction, with a separate map allowed for each arrow. Every triple of distinct pairs fixes a unique projective map, computed using the existing three-point action, with matrices normalized up to scalar. Score each distinct candidate on all pairs by finite division, count a pole as a mismatch, and retain every maximizing matrix and its matching pair indices. At least one map matches three pairs, so a map missed by triple enumeration cannot tie for the maximum. Reconcile the candidate histogram with the total number of triples. Independently enumerate all nonsingular projective maps and score in homogeneous coordinates at orders 7 and 83. Compare the maxima and complete tie sets, and check observed witness matches and poles explicitly.

Before opening the Eye CSV, compare the triple method to all 336 projective maps over F7 on 64 uniform partial injections, 16 at each support size 4–7, and on the full affine, zero-fixed inversion, and shifted double-inversion examples. At F83 use 32 fresh synthetic permutations, eight per arrow support size in table order, generated as three random affine permutations interleaved with two zero-fixed inversions. Draw each affine slope uniformly nonzero and each intercept uniformly, requiring a nonzero middle intercept. Verify bijectivity and exactly two discrepancies against the associated projective composition across all 83 inputs. Include both exceptional inputs in each sampled partial support, then fill it uniformly without replacement. Require the projected map to be the unique best fit at exactly support minus two. Python `random.Random` seeds are 51007 for F7, 51083 for F83 plants and 51199 for the nulls.

Run 199 null packets, one uniform random partial injection per arrow per packet, for 796 null scores. Fix each Eye source set and sample its ordered destinations uniformly without replacement from F83. Use the same maximum-agreement statistic. Report the per-arrow inclusive upper-tail rank `(1 + number of null scores at least as large as the Eye score) / 200` and its four-row Bonferroni adjustment for context. The tail ranks give marginal comparisons, and passage rows can overlap. The exact deficit decides the bound.

A verified deficit of more than two rules out the corresponding single-move attribution in this chart. Deficits at most two pass only this necessary condition. Record `NOTHING` if all four attributions fail, `UNCLEAR` if any survives or a verification is unresolved, and `BLOCKED` if the test cannot run. There is no plaintext prediction or recovery-gate run.

The closest ledger row, I2247-2, lists the two-deviation test as unrun. PROJECTIVE13 tested a strict projective phase model with poles outside its bank. The checker also cites prior common-chart affine-action obstructions. W051 allows two exceptions, uses unweighted distinct pairs in four registered windows, and tests the exact best agreement over all projective maps. The targeted research-map search found the atlas reference but no receipt for this test. [Ideas ledger](../IDEAS.md), [Marathon 98](../MARATHON98_20261107.md), [Passage context atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md).

## What was run

One Python 3.9.6 process ran the standard-library script from the repository root with `python3 -B scripts/work/W051/two_exception_bound.py --started-utc "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"`. It reused the repository's partial-bijection and three-point projective routines. The separate exhaustive scorer enumerated affine maps and maps of the form `v + u/(x-p)` with `u ≠ 0` and used homogeneous cross-products. [Script](../../scripts/work/W051/two_exception_bound.py).

Run start was 09:26:04 UTC. Measured runtime was 327.499 seconds, comprising 8.021 seconds for synthetic controls, 34.804 for the Eye screen and exhaustive replay, and 284.674 for nulls. The four Eye rows used 8,720 triples and 571,704 exhaustive maps per row. The null packets used 1,735,280 triples in total. The 10,769-byte receipt includes the CSV hash, rank chart, distinct pairs, tie sets, plant parameters, and all 796 null maximum scores in packet order. [Receipt](../../results/work/W051/receipt.json).

## Results

| Arrow | Distinct pairs | Required matches | Best matches | Deficit | Triple-derived maps | Tied best maps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P01 | 22 | 20 | 5 | 17 | 1,303 | 4 |
| P03 | 21 | 19 | 5 | 16 | 1,135 | 2 |
| P09 | 27 | 25 | 6 | 21 | 2,321 | 1 |
| P18 | 27 | 25 | 5 | 22 | 2,286 | 14 |

All 21 maximizing witnesses passed homogeneous replay, including eight with a pole on a tested source. For example, P09's unique maximizing matrix `[1,31,76,11]` matched six pairs and had a pole at sorted pair index 13, counted among its 21 mismatches. Output inspection covered the stored witnesses, match masks, and null tallies. The outputs were algebraic certificates.

The F7 oracle agreed on the maximum and every tie across 67 cases. The three structured controls matched 7, 6, and 5 points with zero, one, and two inversions respectively. Across the 32 F83 plants, finite and projective trajectories disagreed at exactly two points each on the full domain. Every partial plant recovered its unique associated projective matrix and matched exactly the support size minus two.

| Arrow | Null best = 4 | Null best = 5 | Null best = 6 | Null best = 7 | Inclusive upper tail | Four-row adjusted tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P01 | 7 | 164 | 28 | 0 | 193/200 | 1.000 |
| P03 | 14 | 170 | 15 | 0 | 186/200 | 1.000 |
| P09 | 0 | 135 | 61 | 3 | 65/200 | 1.000 |
| P18 | 0 | 131 | 66 | 2 | 200/200 | 1.000 |

Every Eye score fell in its matched null range. Zero of 796 null scores passed the two-exception bound.

## Limits

The exclusion covers each of the four observed forward partial mappings when attributed to one rank-at-most-two move in the one declared chart. The interpretation of the aligned windows as shared source material, alternative glyph charts, higher-rank moves and compositions of moves remain open. The null samples model uniform destination injections conditional on each source set, and overlapping passages limit any joint inference. A passing deficit would establish only the necessary bound.

## Next

On synthetic partial arrows, test whether cycle and path constraints can discriminate rank-two moves under one unknown common glyph relabelling before considering a new Eye test (45–60 minutes).

WORK_SUMMARY id=W051 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
