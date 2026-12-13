# W624 — Compare the arrival and departure order of recurring signs (Codex worker, GPT-6, 2026-12-13 10:02:30–10:17:23 UTC)

## Result

The 84 recurring signs across free spans produced 443 pairs in arrival order and 214 in reverse order. The score of 229 had an upper tail of 0.138 under the registered shuffle.
The screen detected all 24 sorted plants and flagged two of 24 negatives, meeting the preset limits.
W3 alone contributed 166 points. The other panels together scored below their shuffle mean.
There is no convincing pooled preference for first-in, first-out (FIFO) retirement here. Weaker or localized preferences could escape this screen.

## Test as fixed before running

Registered 2026-12-13 10:03:11 UTC. Tier 1, Batch 30 E and M. Use W536 screen.load and replay.physical on data/derived/messages.json and trigrams.csv with scripts/corpus.py, raw index 0 removed, ascending ranks, clock 0 = 66, E1 W1 E2 W2 E3 W3 E4 W4 E5. Fix clocks [0,24) and the union of both legs of all 18 pairs in results/eye_passage_context_atlas_20261029/ATLAS.json. No bridging. W548 forecasts between panels and W550 compares consecutive arcs. Targeted ledger and map searches for FIFO and first/last order found no identical test. Here each maximal free span supplies its own arrival order using every sign present there at least twice.

One upper-tail score S = disjoint concordant + overlapping concordant − discordant, pooled raw counts over unordered pairs. Independently enumerate all same-sign endpoint choices retaining only outermost copies and classify four endpoints. Minimum deletions = repeated sign count minus LIS of retirement order in arrival ranks per span, check by quadratic DP. Report components and deletions descriptively only.

M uniformly permutes free cells together within each panel, rejecting any adjacent repeat including joins. Python Random seeded by big-endian SHA256(W624|arm|replicate), independent packets. For positive and negative arms 0–23 use independent M, each with 199 fresh M surrogates (arm-case), then 999 for eye. On positives sort final copies toward first order, trying inverted slot pairs left to right then increasing right slot, restarting after first legal swap. Require final after penultimate, no doubles, all earlier copies unchanged. Stop at local optimum or 10,000 attempts per packet. Require replay, no caps, ≥18 positive and ≤2 negative calls before interpreting E. Inclusive plus-one p ≤ .05 (Holm menu one) gives structural SIGNAL, calibrated miss NOTHING, failed checks UNCLEAR. No decoding or key fit.

### Follow-up 1 — condition on all earlier copies

Before inspecting the primary score, the mask and repeat counts show W2 and W3 dominate pair support. Hold all positions except the last copies of recurring signs fixed within each span, including the set of occupied final slots. Give every legal permutation of those copies equal weight. Compute the exact inversion law by subset recurrence where feasible (limit 300,000 states per span, else report bounds and use 9,999 independent uniform draws). Cross-check by independent sequential sampling, direct enumeration for small spans and exact support counts. Report the attainable extrema, gaps of the primary plants from optimal order, conditional tails and leave-one-panel-out sensitivity as diagnostics only. No change to decision or new discovery claim.

### Follow-up 2 — how much preferential retirement could be missed?

The primary detects all strong plants. For a weaker alternative, use the same fixed final slots as Follow-up 1. No observed span has a binding right-neighbor ban. At each slot independently with probability q retire the earliest introduced eligible sign, otherwise choose uniformly among eligible signs. Use q = 0,.05,.10,.20,.25,.33,.50,.75,1. Compute exact pooled inversion distributions by integer DP, verify q=0 against Follow-up 1 and q=1 by direct greedy replay, and simulate interior doses independently. Use the largest lower-tail critical count with conditional size ≤.05. Report conditional power, probability of at least the observed inversion count and the q crossing of that probability at .05 if monotone (verify stochastic order or qualify). Check earliest-choice counts directly as a mechanism diagnostic, including the number of forced slots. These are sensitivity calculations under one specified mechanism, no second discovery claim.

### Follow-up 3 — allow intermediate returns to move

Fix span singletons, first visits, each sign's count, and which positions are intermediate versus final, but free the occupants of both kinds of return. Enumerate legal orders of intermediate copies by multiset recursion (at most eight interior slots here). Weight each by the exact number of legal final assignments, summing full inversion polynomials. Independently count by a left-to-right recurrence over ordered active signs with remaining interior quotas, guarding immediate repeats. For comparison repeat the recurrence with all interior quotas removed, retaining the exact open/return/close timeline, singletons, natural joins and no doubles. This last contrast changes per-sign counts. Compare both conditional tails descriptively and check tiny legal strings by direct enumeration. No new discovery test.

### Follow-up 4 — location and transition controls

W3 contributes 166 points where its primary mean is about 98. Diagnose concentration by omitting each whole panel, with no change in masks or selection. Compare the pooled score, concordance split, inversion and deletion counts to 9,999 fresh M packets (independent sampler via random.sample and explicit join rejection), 9,999 packets permuting separately per span with the same rejection, and 9,999 directed-edge-preserving uniform trails per span (W550's EulerSampler, both endpoints fixed). Recount by endpoint enumeration. Report inclusive tails only for the original score and omission sensitivities. Check short trail support by exhaustive traversal for spans with ≤8 recurring signs, cap at 100,000 distinct trails per such span. No panel or control selected as a new claim.

### Follow-up 5 — partial sorting under the actual M screen

Follow-up 2 measured a conditional test, so assess the registered raw-score screen directly. Use 4,096 new M skeletons. Visit final slots left to right, flagging each independently with probabilities 0,.05,.10,.20,.25,.33,.50,.75,1 using shared uniform numbers per skeleton. At flagged slots exchange with the earliest arriving, still unretired legal candidate if it improves the order, never revisit the fixed prefix. Respect all joins and the 10,000 proposed swaps limit. Also isolate full sorting in W2 only, W3 only and all other panels together to quantify blind spots of the pooled test. Compare to the original 999 M critical score, fixed across arms. Report rates, inversion reductions and simulation uncertainty as sensitivity only. No optimization or new Eye calls.

### Follow-up 6 — exact M moments for the two dominant panels

W2 and W3 each consist of one free suffix after clock 23. Compute their M support size, exact score mean and variance and expected disjoint/overlap/inversion counts by inclusion-exclusion over adjacent copies and the left join. For the second moment handle identical pairs, shared signs and disjoint pairs separately. Validate by brute-force short multisets and compare against Follow-up 4 (full minus omitted means and variance differences because panels are independent). No changes to the registered tail.

### Follow-up 7 — certify deletion counts and attainable extremes

Produce an increasing subsequence and a partition into equally many decreasing subsequences for each observed retirement permutation. Bound the smallest and largest possible LIS under the exact final-slot constraints of Follow-up 1. For the maximum, enumerate deletion sets from smallest up, checking if the retained ranks in order can be embedded. For the minimum use prefix pigeonhole bounds, decreasing-block witnesses and bounded search if needed (500,000 nodes per span, retain bounds on a cap). Check tiny legal permutations exhaustively and simulate 9,999 conditional packets for a descriptive deletion reference, without a new test. Audit the last-slot inversion law with binding right joins on synthetic spans too.

## What was run

From the repository root run `python3 -B scripts/work/W624/<script>.py` in the order below. Outputs are under `results/work/W624/`. The scripts reuse W536 for input and W550's trail sampler from `scripts/lag4_isomorph_precision.py`. Durations are elapsed seconds per script, with overlap between some runs. All simulations use the registered seed format. Case indices begin at zero.

| Script | Receipt stem | Arms or calculation | Seconds |
|---|---|---|---:|
| fifo | primary | positive, negative, positive-i, negative-i, eye-0 | 58.9 |
| conditional | conditional | exact plus last | 27.7 |
| dose | dose | exact plus dose-q, q printed as a reduced fraction | 23.0 |
| interior | interior | exact | 2.3 |
| robust | robust | packet, span, edge | 187.2 |
| partial | partial | partial, coins | 80.7 |
| moments | moments | exact | 6.9 |
| deletions | deletions | exact extrema plus lis | 16.5 |

## Results

The physical reconstruction agreed with the two derived files for all 1,036 triangles. Removing the nine raw initial cells leaves 1,027 ranks. There are 448 free cells across 19 spans. Ten spans have at least one recurring sign and nine have a pair. W4 has no eligible pairs. The counts below are local to the stated half-open body clocks. A sign recurring in two spans counts once in each.

| Panel | Clocks | Recurring | Disjoint | Overlap in order | Reversed | Score | Delete |
|---|---|---:|---:|---:|---:|---:|---:|
| E1 | 24–52 | 5 | 4 | 3 | 3 | 4 | 2 |
| E1 | 77–98 | 1 | 0 | 0 | 0 | 0 | 0 |
| W1 | 86–102 | 2 | 0 | 1 | 0 | 1 | 0 |
| E2 | 96–117 | 3 | 0 | 2 | 1 | 1 | 1 |
| W2 | 24–101 | 19 | 53 | 57 | 61 | 49 | 12 |
| E3 | 24–62 | 8 | 1 | 15 | 12 | 4 | 4 |
| E3 | 90–136 | 11 | 10 | 19 | 26 | 3 | 7 |
| W3 | 24–123 | 28 | 121 | 151 | 106 | 166 | 18 |
| E4 | 24–56 | 5 | 1 | 4 | 5 | 0 | 2 |
| E5 | 100–113 | 2 | 0 | 1 | 0 | 1 | 0 |
| **Total** | | **84** | **190** | **253** | **214** | **229** | **46** |
| M mean | | 80.94 | 163.77 | 234.98 | 229.78 | 168.96 | 40.99 |

The lifetime endpoint patterns are AABB, ABAB and ABBA in column order. Disjoint pairs always agree. Of the 657 pairs, 467 actually overlap, contributing just 39 net points. W2 and W3 supply 549 pairs together. The score is a raw sum, so its null need not center at zero. M standard deviation was 54.52 and the central empirical 95% interval was 59 to 269. There were 137 ties or exceedances among 999, giving (137+1)/1000 = .138.

All positives scored 514–650 with p=.005 each. The 24 plants used 4,904 swaps in 36,454 inverted-pair attempts, maximum 2,989 attempts in one packet. All retained the earlier copies and had no remaining legal improving pair. Negative scores 301 and 302 each had p=.010, the only two calls. The registered negative limit was met exactly. Both scoring routes and both LIS calculations agreed on the Eye input, the calibration cases, their surrogates and the fresh robustness packets.

### Follow-up 1 — alternative legal retirements

A final copy can fill any slot at least two cells after its penultimate copy, except that a fixed right neighbor can forbid the very last assignment. Different final copies always have distinct signs. In arrival order store the earliest available slot of each sign and the forbidden-last bit. Removing index j (zero based) adds j inversions because all earlier remaining signs will now retire later. Sum those shifted polynomials over legal choices, decrementing waits to a floor of zero. Convolve across spans. The total must equal the product of available choice counts at successive slots, less assignments forcing any banned sign last. The product works because release sets are nested. The observed spans had no binding ban.

This gives about 4.322 × 10^54 legal assignments and 6–448 inversions, mean 224.691, SD 20.202. The exact probability of at most 214 was **.308004**. Direct uniform sequential draws gave 3,039 of 9,999 at or below 214, mean 224.736. Small-span enumeration agreed through eight recurring signs. Omitting W3 gave .68884. All 24 primary plants attained the exact minimum inversion count for their respective earlier copies and slots.

### Follow-up 2 — preferential retirement

For q=a/b and c eligible signs, the first eligible choice has weight b−a+ac and each other choice b−a. The denominator bc is independent of the path at this slot. The exact critical count was ≤190 inversions with size .04508. Of 84 slots, 11 were forced. The earliest eligible sign won 20 of the other 73, compared with a uniform expectation of 16.10.

| q | Mean inversions | Conditional power | Probability of ≥214 |
|---:|---:|---:|---:|
| 0 | 224.69 | .045 | .709 |
| .05 | 213.65 | .134 | .502 |
| .10 | 202.63 | .287 | .305 |
| .20 | 180.64 | .675 | .069 |
| .25 | 169.68 | .827 | .025 |
| .33 | 152.16 | .956 | .0035 |
| .50 | 115.02 | .9996 | .000008 |
| .75 | 60.51 | >.9999 | <10⁻¹² |
| 1 | 6 | 1 | 0 |

Direct simulations of 2,000 packets per interior dose agreed within .0063 in power. The probability of ≥214 crosses .05 between q=.2168579 and .2169190 under this specific mechanism. To see monotonicity, couple both processes using the same random eligible index and same uniform priority coin. Higher q chooses an equal or smaller index. For every rank cutoff, higher q has retired at least as many signs below it in each prefix. At equality the two eligible counts below the cutoff agree, preserving the inequality on the next step. This prefix dominance implies no more inversions. At a first mismatch the dominated permutation has a larger value b instead of a. Swap b with the first later value in [a,b). This reduces inversions and preserves dominance since no intervening value lies in that interval. Iterate to equality. The crossing is a model sensitivity calculation, not an estimate of a cipher parameter.

### Follow-up 3 — movable intermediate copies

With counts fixed, the intermediate-order calculation and the independent sweep agreed coefficient by coefficient. The sweep stores active signs in arrival order, their outstanding interior quotas and the previous active sign. It prohibits immediate repeats and retires only signs with fulfilled quotas. With quotas removed every active sign other than the previous one can make an interior visit or depart. Checks covered 864 grouped ternary cases through length eight.

| Condition | Inversion range | Mean | Probability of ≤214 |
|---|---:|---:|---:|
| Fixed counts, free interior occupants | 3–450 | 226.48 | .27768 |
| Free counts, same event types | 0–459 | 229.50 | .23612 |

The three unavoidable inversions under fixed counts are one each in E1, W2 and W3. This concerns rearrangements under the observed event schedule only.

### Follow-up 4 — location and transition controls

| 9,999 draws each | Mean score | SD | Upper tail | Mean without W3 | Tail without W3 |
|---|---:|---:|---:|---:|---:|
| Fresh M | 169.24 | 54.85 | .1379 | 70.92 | .6185 |
| Span counts fixed | 177.06 | 55.57 | .1790 | 78.03 | .7074 |
| Directed transitions fixed | 201.00 | 53.43 | .3159 | 79.63 | .7079 |

Without W3 the observed score was 63. No single-panel omission produced a smaller tail than .0942 across these checks. The directed control samples labelled Euler trails via uniform last-exit trees and shuffled remaining outgoing edges, then forgets edge labels. Parallel-edge multiplicities are constant for every resulting string. Direct traversal of all 16 spans with at most eight recurring signs gave 1–288 distinct trails each. Every sampled short trail belonged to the corresponding support. Some spans cannot move at all under this control.

### Follow-up 5 — power of the registered score

The original critical score was ≥259. The partial procedure starts from a legal M order and leaves unflagged slots as currently assigned. Follow-up 2 instead draws a new order given the observed releases. These power figures therefore answer different questions.

| Flag probability | 0 | .05 | .10 | .20 | .25 | .33 | .50 | .75 | 1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Calls of 4,096 | 207 | 445 | 821 | 2,017 | 2,688 | 3,473 | 4,055 | 4,096 | 4,096 |
| Rate | .051 | .109 | .200 | .492 | .656 | .848 | .990 | 1 | 1 |

Full sorting in W2 alone gave 2,913 calls, W3 alone 4,096, and all other panels together just 1,140. Each rate has binomial simulation SE at most .00782 conditional on the fixed threshold. Arms share skeletons. At most 127 improving candidate swaps were considered per packet in this implementation. The individual panels were selected for diagnosis after seeing their size and contribution.

### Follow-up 6 — independent exact check on M

For a sign with n copies, contract adjacent-copy bonds into b blocks with inclusion-exclusion weight (−1)^(n−b) times choose(n−1,b−1). Subtract words starting with the fixed left neighbor by placing its first block at the start. Count unmarked block interleavings by binomial coefficients. Enumerate projected words for the marked pair, retaining eligibility even if a repeated sign contracted to one block. For the square of the score each pair contributes one on the diagonal. Cross terms use three signs when sharing one and independent projected orders interleaved by binomial counts for four distinct signs. All 31 small multiset and left-join controls agreed with direct enumeration.

| Panel | Exact disjoint | Exact ordered overlap | Exact reversed | Exact score mean / SD | Fresh M mean / SD |
|---|---:|---:|---:|---:|---:|
| W2 | 43.45 | 64.86 | 62.70 | 45.61 / 26.15 | 45.40 / 26.19 |
| W3 | 98.16 | 140.33 | 139.51 | 98.98 / 46.00 | 98.32 / 46.18 |

The first three numeric columns are expectations. Fresh M estimates subtract the omitted-panel mean and variance from the full ones. W3's 166 is about 1.46 marginal SD above its expectation.

### Follow-up 7 — deletion certificates

The increasing subsequences in `deletions.json` retain 38 of 84 retirements. The matching partitions into decreasing subsequences certify optimality because an increasing subsequence takes at most one element per decreasing part. Ranks are local and zero based. Across legal final assignments, **3 to 64 deletions** are attainable at the extremes. Conditional simulations averaged 44.13 with central empirical 95% interval 39–49, encompassing the observed 46.

For maximum LIS, try deletion sets by size and place the next retained rank whenever available, filling gaps from the released deleted ranks. Exchanging a later retained rank into its earliest feasible slot only delays a filler that stays eligible. For minimum LIS, a prefix ending at slot t contains only ranks up to the maximum released rank R. By slot R+1 a larger rank must have appeared if that slot exists. Iteration lower-bounds LIS. Search partitions into decreasing chains from that bound upward, processing ranks largest first. Each task's earliest slot is the later of release and one after its chain predecessor. Sorting by these earliest slots gives a legal schedule exactly when each fits by its sorted position. Prune if even prepending every still unassigned rank cannot achieve that. The largest search visited 192,302 nodes. Both extrema matched exhaustive orders on 946 small release profiles. Another 1,134 synthetic spans with binding right joins passed exact inversion counting and support checks.

## Limits

This is one pooled directional test on previously exposed material. The registered comparison conditions on counts, masks and no adjacent repeats. It does not model every other dependency. Span boundaries censor true introductions and departures. Deleting a retirement means omitting it from the order comparison, without editing the message. There was no readable-output selection, plaintext trial, fitted key, or recovery gate. The source of the W3 contribution remains unknown.

## Next

No further W624 scan proposed. The registered comparison, exact retirement constraints, movable returns, panel and transition controls, sensitivity to weak and localized planting, and deletion witnesses address the stated alternatives. I stopped short of the hour because more draws would only refine tails already clear of the cutoff. Changing the masks, selecting new subgroups or fitting a source would require a different hypothesis.

WORK_SUMMARY id=W624 verdict=NOTHING readable=no gate=none eye_data=yes minutes=15
