# W647 — Measure the surviving path after erasing loops (Codex worker, GPT-6, 2026-12-14T01:20:20Z–2026-12-14T01:40:50Z UTC)

## Result

The 19 free spans retained 169 of 448 vertices. Ordinary shuffles scored at or below that length about 79% of the time and trails with identical directed edges about 94%.
Only 4 of 24 positive controls passed both tests. All 24 already had the shortest paths their edges allowed.
Even perfect reordering of the Eye edges can only reach 137, above the ordinary 5% cutoff of 128.
The joint screen is underpowered. It provides no evidence of extra loop erasure and cannot rule out a preference for short paths.

## Test as fixed before running

Registered 2026-12-14T01:21:15Z. Batch 31 E and M. Published all-nine properties, openings and atlas already exposed. No reserved data, plaintext, fitting or gate. Targeted searches of notes/IDEAS.md and data/research-map.json for loop erasure, last exit/departure and Euler trails found lag-four Euler controls but no matching test. W559 averages over all starts in whole suffixes. W576 counts nested and crossing doubletons. Here only the actual start of each intact free span contributes, once.

* Reuse W550 load and W536 physical replay against scripts/corpus.py, data/derived/messages.json and trigrams.csv in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Drop raw index zero, rank ascending, check head 66. Freeze body [0,24) and both legs of 18 pairs in results/eye_passage_context_atlas_20261029/ATLAS.json. Never bridge gaps.
* One statistic T. Append new ranks to an empty stack per maximal free span, truncate through each revisited rank inclusive, sum final vertex counts (closed span contributes one). Replay every path by following final departures until the terminal rank. M uniformly permutes all free cells together within each panel conditional on no doubles including joins. D uses W576's uniform Wilson/last-exit Euler sampler independently with replacement per span, fixing endpoints and directed edge counts. Verify every draw and all directed multiplicities. Check tiny spaces exhaustively.
* Python Random seeded by big-endian SHA256(W647|arm|replicate). For i=0..23 independent M packets (base, neg). On base take shortest of 64 D draws **per span**, uniform random ties (pick), a count-preserving interior permutation as specified by W647. Negatives are ordinary neg draws. For each packet draw 199 fresh M and 199 fresh D references (posM,posD,negM,negD). Eye uses 999 each (eyeM,eyeD, replicate 0). Draw in natural panel and increasing coordinate order, reference packets outermost, selection span outermost. No selection in reference draws. Two inclusive lower tails (1+#≤T)/(1+B), Holm .05 requires min≤.025 and max≤.05. Require ≥18/24 joint positive calls and ≤2/24 joint negative calls. Failed calibration or replay gives UNCLEAR even on a miss, otherwise call SIGNAL or miss NOTHING. Report E descriptively either way. No other discovery tests.

### Follow-up A — Exact conditional law

Before inspection, enumerate simple start-to-terminal paths, weight by directed spanning-tree completions via complementary minors and parallel edge counts. Check total mass against an independent tree count and compare with literal enumeration on small graphs. Convolve over spans. Distinguish unique trail, unique surviving path and constant length. Report exact D tail, minimum achievable tail, variability and best-of-64 sensitivity, including the cost of fixed spans. Diagnostic only.

### Follow-up B — Separate selection failure from a structural power limit

Fixed 2026-12-14T01:22:46Z after observing 4 joint positive calls, before evaluating the limits. For every original base and negative M graph and for E, BFS gives the smallest possible surviving length per span. Check against the minimum of A. Compare that oracle with the original 199/999 reference banks, report separate and joint calls, no new hypothesis. Also compute exact D sensitivity to best-of-k (1, 2, 4, 8, 16, 32, 64, infinity per span) and an independent 19,999-packet M reference (arm precision, one replicate per draw) for the common M distribution. Quantify finite-bank probabilities by independent binomial counts for the two tails given T, both .025/.05 assignments with overlap removed. This diagnoses the calibration on these graphs and the given draw budgets only.

### Follow-up C — Exact ordinary shuffle

Fixed 2026-12-14T01:25:18Z after seeing the primary tails. Independently count M for these panel multisets, with the same masks and join constraints. Condition on count allocations among spans, combine equivalent multiplicity profiles with exact integer weights. Within a span use inclusion-exclusion on bonds between consecutive copies to forbid doubles. In each contracted unrestricted word, erasure is unchanged. For a fixed simple path use the generating function for unrestricted walks erased to that path, retaining first and last rank to enforce joins. Cross-check by brute force for small panels, independent counts ignoring paths for full panels and the fresh M sample. Use the resulting distribution to replace Monte Carlo uncertainty in the diagnostic power calculation. No change of rule.

### Follow-up D — Does the power ceiling generalize across M packets?

Fixed 2026-12-14T01:28:07Z. All 24 selected packets attained their BFS floors. Reuse the 19,999 precision M packets, now recording joint (ordinary T, absolute graph minimum), identifying path-unique spans by deleting each distinct edge of one shortest path and retesting reachability. Verify minima independently via a reverse walk over directed predecessors. Report the ceiling on joint power from the M .05 condition alone, averaging its finite-bank rejection probability at each floor (also the exact-reference cutoff), and a conservative bound on passing ≥18 of 24 independent positives using a one-sided 99% Hoeffding upper bound. Describe the mean improvement by span, the contribution fixed by unique paths, and conditional results on E. No extra Eye tests or relaxed success rule.

### Follow-up E — Which constraints remove the variation?

Fixed 2026-12-14T01:29:31Z. Keep the original T on exactly the same spans. Between M and D, count two intermediate conditional distributions on E and all 48 original calibration graphs. First condition on the rank multiset of each span and then also fix its two endpoints. Use C's counting identities and compare with permitted permutations in small cases. Record means and variances, plus how often each has constant score. Quantify the average variance remaining at each step across the 48 ordinary graphs, separately recording E as a fixed graph. These are descriptive decompositions of the calibration, no extra significance tests.

### Follow-up F — Joint power with perfect selection

Fixed 2026-12-14T01:29:31Z. On the same precision graphs, compute exact D probability of the graph floor using only shortest paths and tree counts. Check all 49 original packets against A. Use this to sharpen D's M-only ceiling to the joint probability of calling a perfect selector and lower-bound the 64-draw selector by the probability of hitting every floor and being called. Compare inclusive D alone at .05, M alone and joint for 199 and 999 controls and infinite references. These are diagnostic counterfactuals, never alternative criteria for success.

### Follow-up G — Quantifying loss from unique paths

Fixed 2026-12-14T01:32:13Z. On the same precision M ensemble partition T into U (sum on spans with a unique surviving path) and V (sum on the others). Report Var(U), Var(V), covariance and the floor and attainable reduction by number of unique spans. Estimate mean residual variance after conditioning on directed edges by an independent D twin (arm twin, same replicate number) via E[(T−T′)²]/2. Each span with a unique path must have identical twin score. As a sensitivity calculation only, compare ordinary-shuffle rejection at each oracle floor to rejection when both target and reference discard their own unique-path terms, with a split-sample reference distribution of V (even references for odd queries and vice versa). Include a matched split-sample full T comparison. Use the same 199-reference binomial integral and D floor as F. This paired diagnostic preserves the uniqueness selection in both sides. No new Eye comparison, promotion or rescue of calibration.

### Follow-up H — Independent certificates for the floor and the full D law

Fixed 2026-12-14T01:33:27Z. For every original span on each of the 49 packets, construct a shortest source-to-root path, force last edges toward the root along a shortest-distance tree and exhaust deterministic outgoing orders. Save witnesses and distance potentials and check independently that the walks attain the lower bounds, replaying all directed edges. For E, enumerate simple paths backwards on the uncontracted graph with F's sparse integer elimination, then convolve exact masses a second way by polynomial evaluation in a base exceeding all possible coefficients. Independently recompute the primary decisions from stored reference histograms and verify the M cutoff with the fresh sample. This checks the floor obstruction without a new test.

### Follow-up I — Legal-swap witnesses and selection replay

Fixed 2026-12-14T01:34:13Z. W647 prescribes a full Euler permutation as the plant. Verify the more general Batch 31 exchange convention explicitly by producing a sequence of within-span swaps from each M base to that exact selected permutation, never introducing doubles, including joins. Try strict improvements first, use a legal temporary exchange only if stuck, at most 10,000 attempts per packet. Do not select a replacement. Independently replay all candidate scores, tie choices, saved paths and each final transition multiset.

### Follow-up J — Hold the unique spans fixed in the diagnostic

Fixed 2026-12-14T01:38:02Z after G showed that dropping unique-path terms also changes the composition of each packet. On the original 48 ordinary M packets only, hold every unique-path span fixed, freely reshuffle all remaining ranks per panel subject to joins, no doubles and each remaining span still admitting multiple paths. This conditions on the full unique-span selection event. No Eye run. Draw 995 references per graph (five independent banks of 199) with arm matched and replicate 0–47, base then neg, references outermost. Reject per panel, verify the path-status event by a second algorithm. Report mean conditional variance, M-only and joint rejection at each floor and on original ordinary orders, integrating D over 199 draws from its exact CDF. Compare against identical graphs using exact M probabilities for a 199-draw bank. Keep failures and attempt counts. The changed null is diagnostic only.

## What was run

From repository root use Python 3.9.6 with `python3 -B scripts/work/W647/<file>.py`, in the order below. All data files are under `results/work/W647/`. Times are elapsed seconds per script, with at most two single-process jobs concurrent. The first four registration times above were transcribed from the corresponding shell calls to `date -u` because quoted here-documents initially retained the command literally.

| File stem and arguments | Receipt stems | Seconds |
|---|---|---:|
| trial | controls, eye | 64.59 + 6.30 |
| exact | exact | 73.86 |
| precision | precision | 48.00 |
| ordinary | ordinary | 157.20 |
| totals | totals | 9.37 |
| power647 | power | 2.12 |
| ceiling collect, then ceiling | floors, ceiling | 74.23 plus summary |
| layers | layers | 3.19 |
| joint | joint | 169.32 |
| unique | unique | 263.43 |
| certify | witnesses, audit | 4.15 |
| swaps | swaps | 11.52 |
| matched | matched | 123.88 |

An earlier M enumeration (288.39 s) assigned singletons individually. Grouping unrestricted singletons by multinomial coefficients reproduced every panel bin and pooled bin. Only the grouped receipt is retained. Two initial import collisions with earlier workers' modules were corrected before the affected diagnostics ran. No unfinished trials.

## Results

### Frozen test

| Input | M ≤.05 | D ≤.05 | Both after Holm |
|---|---:|---:|---:|
| Shortest of 64 per span | 5/24 | 23/24 | 4/24 |
| Independent ordinary negatives | 2/24 | 2/24 | 0/24 |

Positive calls were indices 0, 1, 14 and 15. Index 6 cleared M alone with .020 but D was .105. The earlier preliminary count of four for M alone missed the inclusive .050 at index 14. The required 18 joint hits failed. The following Eye measurements are descriptive.

| Reference | Trials ≤169 | Ties | Plus-one tail | Exact tail | Exact mean ± SD | Highest score with exact lower tail ≤.05 |
|---|---:|---:|---:|---:|---:|---:|
| M | 799/999 | 18 | .800 | .788712 | 156.071 ± 16.818 | 128 |
| D | 954/999 | 11 | .955 | .942368 | 156.228 ± 7.805 | 144 |

M and D each used 9,552 calibration references and 999 Eye references. The 29,184 candidate trails for planting were separate. For M, each labelled permutation has equal probability and every rank string has the same number of labellings. Rejecting illegal joins or internal doubles preserves uniformity. The independent M draw used direct random sampling without replacement. For D, Wilson walks select a last-exit tree toward the terminal. Each labelled tree has the same product of inverse nonroot outdegrees. Put tree exits last and randomize remaining exits at each rank. On an Euler graph this exhausts all edges, with the same number of orderings for each tree. Forgetting edge IDs divides all counts by the same product of parallel-edge factorials.

The stack agrees with final departures because the last visit to the first rank removes everything above it, then the remaining suffix cannot revisit that rank. Repeat on the suffix until the terminal. Tiny checks covered 29,523 words, including doubles, and 513 legal directed graphs with 29,115 labelled exit orders, 21,423 complete and 1,533 distinct rank strings. Replay I verified the exact random ties and selected strings with 5,452 legal swaps in 5,954 attempts (maximum 335 per packet). Only span interiors moved. Endpoints and joins remained legal throughout. Directed counts match at the completion of every rearrangement.

### Where path length can change

Trails count distinct ordered rank strings, paths count distinct final simple paths. The ranges give extrema, with gaps allowed. The last columns estimate how often the span has a unique path and the mean reduction possible on the 19,999 ordinary M draws.

| Body span | Trails | Paths | Eye | Possible length | Unique on M | Mean reduction |
|---|---:|---:|---:|---:|---:|---:|
| E1 [24,52) | 24 | 6 | 15 | 11–18 | 20.8% | 1.765 |
| E1 [77,98) | 1 | 1 | 3 | 3 | 49.6% | 0.877 |
| W1 [24,28) | 1 | 1 | 4 | 4 | 100.0% | 0.000 |
| W1 [56,59) | 1 | 1 | 3 | 3 | 100.0% | 0.000 |
| W1 [86,102) | 2 | 2 | 7 | 6–7 | 67.8% | 0.454 |
| E2 [24,33) | 1 | 1 | 9 | 9 | 99.1% | 0.007 |
| E2 [61,64) | 1 | 1 | 3 | 3 | 100.0% | 0.000 |
| E2 [96,117) | 3 | 2 | 13 | 7–13 | 66.3% | 0.625 |
| W2 [24,101) | 1,387,968 | 55 | 18 | 11–34 | 3.7% | 5.007 |
| E3 [24,62) | 288 | 16 | 12 | 6–18 | 12.9% | 2.706 |
| E3 [90,136) | 570 | 8 | 11 | 10–24 | 7.3% | 3.407 |
| W3 [24,123) | 92,759,007,168 | 3,930 | 15 | 9–44 | 2.2% | 5.891 |
| E4 [24,56) | 8 | 2 | 11 | 11–12 | 18.5% | 2.216 |
| E4 [107,118) | 1 | 1 | 11 | 11 | 97.1% | 0.030 |
| W4 [24,33) | 1 | 1 | 9 | 9 | 99.1% | 0.007 |
| W4 [66,67) | 1 | 1 | 1 | 1 | 100.0% | 0.000 |
| W4 [110,119) | 1 | 1 | 9 | 9 | 98.7% | 0.012 |
| E5 [24,32) | 1 | 1 | 8 | 8 | 98.9% | 0.008 |
| E5 [100,113) | 2 | 2 | 7 | 6–7 | 87.9% | 0.148 |

Ten spans fix 60 surviving vertices. The other nine contribute 109 with a minimum of 77. All ten fixed paths also have unique Euler strings here. Across the 912 original M calibration spans there were 566 unique trails, 609 unique surviving paths and 611 constant lengths. The 19 Eye graphs admit 48,695,111,345,162,444,718,735,360 joint trail packets. The actual surviving rank sequences are in `eye.json` under `paths`. No plaintext was produced or assessed.

### Follow-ups A, B and H — Can any ordering pass?

For each simple path P to the terminal, fix its labelled exits. Each remaining vertex must lead into P without cycling. By the directed matrix-tree identity, the number of completions is the determinant of the out-Laplacian with P's rows and columns deleted. Multiply by the product of multiplicities along P, summing over paths at each length. A nonroot vertex with one outgoing arc has no choice, so contracting its forced chain leaves the same determinant. Every such path extends to a tree because every rank can reach the terminal. The original Euler trail proves this reachability.

Across 931 graphs (19 spans × 49 packets), the path sums covered 213,109 simple paths. Counts agree with full uncontracted tree totals and literal trail histograms on all 832 graphs with ≤2,000 strings. For the 4,033 Eye paths a second enumeration went backwards and used sparse integer row elimination on the original graph. Multiplication of polynomials as large integers with digit widths exceeding all coefficient sizes reproduced both complete pooled histograms. Exact counts and denominators are in `audit.json`.

A distance potential h vanishes at the terminal and satisfies h(x) ≤ 1+h(y) on every arc x→y. Thus every path from the start has at least 1+h(start) vertices. `witnesses.json` provides potentials and legal Euler strings attaining that bound in all 931 spans. Replay checks every arc count and every step down the potential. This gives a certificate independent of Monte Carlo search.

At T=137 the inclusive D mass is .0000066113 but M is .134427. The original Eye reference banks would give .001 and .160 respectively. Even this extremum fails. All 456 positive span choices were already shortest. Substituting graph minima for the 24 negatives would yield 9 joint calls, compared with 4 for the original positive graphs. This latter comparison describes the graphs after *changing* the negatives into optimal plants.

For a span with D cumulative distribution F the minimum of k draws has survival probability (1−F(t))^k above t. Convolve these independent laws. For a fixed selected score the number of references at or below it has a binomial law under each null. With 199 draws the cutoffs are 4 and 9 such references, with 999 they are 24 and 49. Add probabilities of both assignments of the two cutoffs and subtract their overlap. The following averages use the original 24 positive graphs and fresh 199-draw banks in this calculation.

| Offers per span | M alone | D alone | Joint | Attain graph minimum |
|---:|---:|---:|---:|---:|
| 1 | .041 | .041 | .004 | .007 |
| 2 | .109 | .282 | .034 | .043 |
| 4 | .175 | .727 | .108 | .190 |
| 8 | .220 | .921 | .172 | .492 |
| 16 | .242 | .953 | .199 | .797 |
| 32 | .250 | .958 | .207 | .955 |
| 64 | .251 | .958 | .20838 | .995 |
| Perfect | .251 | .958 | .20851 | 1 |

### Follow-up C — Exact ordinary counts

For each panel, distribute its free rank counts among the spans, weighting equivalent allocations by their multiplicities. Given an allocation, legal span strings are independent and uniform. Track multiplicities of any forbidden join ranks separately. All spans with two fixed neighbors here have distinct neighbors.

For unrestricted words, let X denote the sum of letter variables and let S be the sum over a prescribed ordered simple path's ranks. The generating function of words erasing to that path equals the product of its letter variables times (1−X+S)/(1−X). Indeed, after emitting a path rank, allow arbitrary returns to it while avoiding all previous path ranks. With remaining alphabet sum R including the current rank x, these returns contribute 1+x/(1−R). The factors telescope. Equivalently, count unrestricted words beginning with that distinct prefix, then ending or immediately repeating one of its ranks. This is a counting identity. The two sets of words need not be identical.

For each rank of multiplicity c, inclusion-exclusion on the c−1 bonds between successive copies contracts to m copies with weight (−1)^(c−m) times binomial(c−1,m−1). Contraction leaves erasure and endpoints unchanged. For the distinct prefix choose zero or one copy per rank, with m choices if selected, dividing by m! for indistinguishable copies. Force q specified distinct endpoint ranks into the set. Let B[k] sum these weights over sets of k ranks, multiplying by the factorial of the remaining word length. Subtract the cases extending to another distinct rank. The count at length k with those endpoints fixed in their specified positions is

```
(k−q)! × (B[k] − (k+1−q) B[k+1]).
```

The extra rank can be any of k+1−q unforced members. Exclude forbidden endpoint events by inclusion-exclusion. For coincident fixed start and end in the intermediate control only length one contributes, obtained from the one-required-rank calculation. Tests include 125 tiny panel cases and 42 endpoint cases. A separate left-to-right recursion remembering the previous rank's remaining multiplicity and all special join ranks reproduced all nine panel totals. Direct M sampling gave .78744 at 169 and .13136 at 137, also a cutoff of 128. Its maximum cumulative discrepancy from the exact law was .00308 or less.

### Follow-ups D, E and F — Generalization beyond the 24 positive graphs

The 19,999 precision packets averaged 156.10 vertices and their optimal rearrangements averaged 132.94. On average 12.30 spans had unique paths, contributing 79.66 vertices, and only 3.96 spans could be shortened from their sampled order. A path is unique exactly when deleting any one of its ordered rank pairs, including all parallel copies of that pair, breaks start-to-terminal reachability. An alternative simple path must omit at least one such pair. The two BFS directions agreed on minima.

| Conditioning | Eye mean | Eye variance | Eye constant spans | Mean variance on 48 M graphs | Mean constant spans |
|---|---:|---:|---:|---:|---:|
| M | 156.07 | 282.84 | — | 282.84 | — |
| Also span counts | 154.72 | 206.93 | 9 | 231.01 | 7.75 |
| Also endpoints | 158.57 | 188.05 | 9 | 210.48 | 7.88 |
| Also directed pairs | 156.23 | 60.92 | 10 | 100.73 | 12.73 |

For each precision graph, sum shortest-path masses from a breadth-first predecessor graph and sparse minors. All 49 original packets matched A at their minima. At each graph's optimum the joint rejection probability bounds every selection strategy from above by monotonicity. Multiply it by the probability of reaching every span minimum with 64 offers for a lower bound on that selector's power. The latter event averaged .98125. Bounds below are averages on the sampled graphs.

| References | Perfect M only | Perfect D only | Joint lower for 64 | Perfect joint upper |
|---|---:|---:|---:|---:|
| 199 | .35972 | .99577 | .34968 | .35528 |
| 999 | .36417 | .99672 | .35546 | .36114 |
| Exact | .36832 | .99690 | .35983 | .36562 |

With independent graphs from M, the one-sided 99% Hoeffding upper confidence bound for the mean M-only ceiling at 199 is .35972 + sqrt(log(100)/(2×19999)) = .37046 rounded up. On that confidence statement, the probability of at least 18 successes in 24 independent positive cases is at most .000176 by the binomial tail, even before checking negatives. This is a power calculation for the calibration design.

### Follow-up G — Unique paths and sensitivity

An independent Euler twin for each precision packet estimates mean variance within a directed graph as half the mean squared difference, 98.97 (Monte Carlo SE 1.06). This is about 35% of the total M variance. The unique spans always gave identical paths in the twins.

Across graphs the sum U from unique spans had variance 194.31 and the sum V from other spans had variance 317.72. Their covariance was −114.67. Thus dropping U increases the variance of the score across M, even though no Euler ordering can change U within a packet. Using opposite even/odd halves for the empirical M references, the average perfect-selection joint probability with 199 references fell from .358 to .314 when dropping U from both targets and controls. The number of terms in V varies by packet.

| Unique spans | Graphs | Mean U | Mean V | Mean minimum | Mean possible reduction | Joint at minimum | Drop U |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 1,027 | 60.26 | 97.75 | 130.59 | 27.42 | 0.412 | 0.006 |
| 11 | 3,810 | 68.62 | 89.52 | 132.15 | 25.99 | 0.374 | 0.033 |
| 12 | 6,515 | 77.66 | 79.94 | 133.59 | 24.02 | 0.341 | 0.157 |
| 13 | 5,516 | 85.57 | 69.58 | 133.37 | 21.77 | 0.351 | 0.472 |
| 14 | 2,416 | 93.48 | 58.92 | 133.09 | 19.32 | 0.362 | 0.818 |
| 15 | 539 | 99.79 | 47.35 | 131.17 | 15.97 | 0.372 | 0.933 |

Shown are strata with ≥500 samples. All strata are in `unique.json`. More unique spans leave less length to remove on average. The ability to clear the pooled M threshold also depends on the lengths imposed by those spans. This table describes associations across random graphs.

### Follow-up J — Matching unique spans

The matched reference keeps the actual sequence on each unique span of a synthetic packet. For the other spans, panelwise rejection sampling keeps the residual multiset and checks both joins and the requirement that every resampled span have more than one possible path. Two checks agreed on every accepted span and on all 513 tiny legal graph classes. One deletes edges of a shortest path. The other searches for a first divergence from the last-departure path that can still reach the terminal without revisiting its prefix. Selection by uniqueness is thus part of the conditioning.

Across 47,760 references the sampler used 658,955 panel proposals, at most 42 for one accepted panel. The mean conditional variance was 157.83, compared with 282.84 under M. The matched M comparison at the minimum passed 107 of 240 banks, and the original ordinary orders passed 9. Integrating over fresh D references gives the following 199-draw call rates.

| Order | M alone | Matched alone | M and D | Matched and D |
|---|---:|---:|---:|---:|
| Original ordinary | .046 | .038 | .018 | .014 |
| Optimal | .308 | .446 | .287 | .429 |

Holding the unique spans and their selection fixed raised estimated joint sensitivity by 14.2 percentage points on these 48 graphs. Even that conditional comparison remains far below the calibration target. This changes which arrangements are possible on the other spans too, so it cannot isolate a causal cost of each unique span.

## Limits

The 19 intact spans cover only 448 body cells. The graph minimum of 137 applies to exactly these endpoints and directed multiplicities. It precludes a pass with the original M bank and with the exact M distribution. A fresh finite bank could fluctuate. Power estimates assume independent random packets and references under the declared laws. The extreme best-of-64 perturbation need not resemble a real encoding process. No additional statistic or conditional variant can replace the failed calibration in this item.

This finishes the item early because both null laws are counted exactly, attainable extrema have constructive certificates, and even a perfect optimizer was evaluated. More Euler choices or reference draws cannot remove the obstruction. Changing starts, windows or the required pair of nulls would change the question.

## Next

No further run of this screen is warranted.

WORK_SUMMARY id=W647 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=20
