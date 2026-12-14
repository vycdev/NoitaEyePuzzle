# W663 — Measure return times of individual directed edges (Codex worker, GPT-6, 2026-12-14T05:19:46Z–2026-12-14T06:10:10Z UTC)

## Result

Of the 19 free spans, only W2’s contains repeated directed pairs. Their two gaps sum to 59 steps, near the middle of the exact distribution.
With the transitions held fixed, 59.90% of W2 trails space them at least that far apart.
The test caught 9 of 24 plants and called 1 of 24 negatives. Thirteen plant graphs had no eligible gap, so even perfect choices could not meet the required 18 detections.
In a separate experiment matching W2’s two doubled pairs, the test caught 1,015 of 1,024 plants. That narrower calibration cannot replace the original one.
The verdict is **UNCLEAR**. These two pairs provide no lead on deliberate spacing, and the screen cannot rule it out in general.

## Test as fixed before running

Registered 2026-12-14T05:20:37Z. Batch 32 E, A, M. All nine published bodies, openings, atlas and W647's span layout already exposed. No reserved test, plaintext, fitting or gate. Targeted searches in notes/IDEAS.md and data/research-map.json for edge returns, return times, directed Euler, bigram gaps/spacing and repeated ordered pairs or directed edges found I2237-4 on pair uniqueness but no matching spacing test. W576 counts crossing and nested symbol repeats, W647 measures loop-erased path lengths. Here the repeated object is an ordered transition and its multiplicity is conditioned on.

* W550 load via W536 checks messages.json and trigrams.csv in data/derived against physical reconstruction and scripts/corpus.py. Drop external raw cell zero, rank ascending, check body head 66. E1,W1,E2,W2,E3,W3,E4,W4,E5. Mask [0,24) and both legs of all 18 pairs in results/eye_passage_context_atlas_20261029/ATLAS.json. Within each maximal unmasked span of length n sum differences of consecutive start indices for each repeated directed edge. Divide this sum by n−1 (singleton scores zero), add across spans. No bridges. Replay with last minus first per edge. Exact integer comparisons via common denominator.
* D alone, independent W576 uniform directed Euler trails per span with endpoints and directed counts fixed. Check tiny labelled exit orders and actual sampler frequencies on parallel-edge examples. Count distinct trails by W550 support, enumerate all spans with ≤100,000 trails and record ranges. Certify constants directly when no repeated edges. If E is invariant, certify and stop. Otherwise 999 D reference packets for E. One upper tail, inclusive (1+#≥observed)/(1+B) ≤ .05, Holm menu one.
* Independently shuffle all free ranks together within each panel conditional on no doubles including joins (M). On each of 24 M bases take the first maximizing **whole packet** among 256 independent D packets. Use 24 independent ordinary M negatives. Test each against 199 fresh D packets from its own graph, no optimization on references. Python Random seeded by big-endian SHA256(W663|arm|replicate), zero-based, arms base, pick, neg, posD, negD, eyeD (0). Natural span order within packet, including constants. Require ≥18 positive and ≤2 negative calls plus verified replay for SIGNAL on a hit or NOTHING on a miss. Failed calibration means UNCLEAR. Report calibration separately.

<details>
<summary>Follow-up rules recorded before each diagnostic</summary>

### Follow-up A — Exact conditional law

Fixed before inspection. If there is variation, extend enumeration to larger graphs by merging prefixes with identical remaining edge counts and current vertex. Each interior cut contributes the number of ordered pairs used on both sides. Check against literal trails on small supports and independent determinant totals. Derive per-span minima, maxima and their mass, convolve to obtain exact inclusive tail, best-of-256 and perfect-selection sensitivity at the stated reference sizes. Limit to 500,000 residual states per span, use bounds if necessary. Diagnostic only.

### Follow-up B — Independent enumeration of the two gaps

Fixed 2026-12-14T05:21:54Z after seeing two repeated pairs in W2 and a different attainable score. Enumerate W2 backwards directly with a distinct count per successor, pruning only exhausted dead ends. Retain the joint integer table of the two gaps and witnesses for the extrema. Compare marginal sums by total score against A, including multiplicities. Report the two individual ceilings, simultaneous attainability and any dependence, descriptively. Check both orientations on tiny graphs. No extra Eye tests.

### Follow-up C — Why did calibration fail?

Fixed 2026-12-14T05:22:29Z after seeing 9/24 and 1/24 calls. For 19,999 additional independent M packets (arm incidence, replicate 0..19998), count eligible gaps and packets with any. Bound unconditional power by that rate even if every eligible case is detected. Give a one-sided 99% Hoeffding upper bound and resulting binomial chance of ≥18/24. Independently estimate the same rate on 4,096 M packets from direct shuffle and rejection (arm direct). Recount by length minus distinct edge count versus explicit start lists. Compare by span. For the actual W2 graph use A's full distribution to separate finite reference noise, ties and plant strength (best of 1, 2, 4, 8, 16, 32, 64, 128, 256, oracle with 199 and 999 references or exact critical value). No regrading.

### Follow-up D — Conditional power ceiling beyond eligibility

Fixed 2026-12-14T05:25:59Z. Reuse C's 19,999 graphs. Compute exact score distributions on repeated-edge spans of length ≤46 by A, then convolve. Give all packets with longer contributing spans or unresolved distributions perfect power as an upper bound. Quantify loss from forced gaps and top ties under perfect selection with 199 references, using Hoeffding and a binomial tail as in C. Independently estimate the full finite design by 4,096 new M packets (arm population) and 455 independent D scores per packet (arm bank), skipping zero-contribution spans. Use order statistics to average over all ways to put 256 in the plant bank and 199 in the reference bank. Also score the literal first 256 versus the last 199, and the first draw alone versus the last 199. Check the averaging identity by brute force on tiny tied score lists. Bound mean power and false-call rate with two-sided 99% Hoeffding bounds separately, no regrading or Eye inference.

### Follow-up E — Would a different spacing policy evade the same screen?

Fixed 2026-12-14T05:27:35Z after seeing the joint ranges, observed gaps and total histogram. On the fixed W2 graph only, retain the original sum as the detector. Compare best of k independent uniform trails chosen by total, shorter gap, gap 34→25 alone, or gap 62→13 alone (k=1,2,4,8,16,32,64,128,256 and the limit). First ties, so a winning level retains its conditional D distribution. For each policy compute power at the exact and 199/999-reference rules and probability of total **at most** the observed sum, as a diagnostic of how compatible that particular selection process is with the score. Give the first listed finite k at which this latter probability falls below .05/4 for each policy, using monotonicity only if established. Audit by independent direct order sampling on the graph and exhaustive tiny ties. This is post hoc model sensitivity, no extra discovery tests or population claim.

### Follow-up F — Exact top ties for the calibration graphs

Fixed 2026-12-14T05:28:46Z after A exceeded its branch-state cap on several large W3 control graphs. Compute the maximum and its multiplicity by searching simultaneously from the two ends of a trail, stopping when both ends have visited every repeated edge. Minimize the sum of first-hit offsets from both ends. Use shortest-path lower bounds and count remaining Euler completions by a directed Laplacian minor. For two double edges handle disjoint intervals by their sum bound, certify only if strictly beaten. Compare to A on all available cases and to exhaustive trails on small examples. Limit to 1,000,000 search nodes per active span. Convolve top masses by multiplication. Report the probability that a perfect selector passes the 199-reference test on each of the 24 positive graphs, and whether the selected packet attained its actual ceiling. No calibration replacement.

### Follow-up G — Bound the population ceiling with long-span ties

Fixed 2026-12-14T05:30:35Z. Extend D on the same 19,999 incidence packets by counting top ties for all active long spans with F (2,000 visited nodes per long span, unresolved or disjoint receives perfect power). For short spans use the exact D method. Verify top masses against literal enumeration on small graphs, recheck the determinant with degree-one contraction on E and the primary controls. Report by number of eligible gaps, separate Monte Carlo and exact-reference ceilings, and the same one-sided 99% bound for this final population estimate. All overlapping population summaries are diagnostics, no joint confidence claim.

### Follow-up H — Can the eligibility ceiling be proved without sampling?

Fixed 2026-12-14T05:32:30Z. Derive a deterministic upper bound for P_M(any eligible gap) by independent panels. For the two long single-span panels use inclusion-exclusion through triples of distinct offending directed edge types. Count via marked occurrences joined into paths and run compression, with the fixed left seam. For panels with several spans, union-bound over pairs of disjoint equal transitions in a common span. Keep all no-double constraints in the denominator. In the numerator relax seams and adjacencies incident to the four pinned cells, retaining no doubles on the remaining path fragments. Count via inclusion-exclusion on contiguous blocks of equalities. Check against exhaustive multiset words with parallel transitions, repeated runs, shared endpoints and seams. Compare with C. Report the resulting unconditional ceiling and binomial probability bound whether or not below .75. This bounds average power under M, not a deterministic limit on the number of successes out of 24.

### Follow-up I — Exact incidence by counting trails with no repeated pair

Fixed 2026-12-14T05:37:46Z after H's 0.70308 upper bound. Seek the exact probability under M that every span uses each transition at most once. Use a second derivation. Mark forbidden self-transitions and repeated edges by inclusion-exclusion in Euler counts with an extra hub for unmarked transitions. Evaluate by a determinant expansion grouped by rank multiplicity. For split panels condition on free-rank allocations, treating boundary ranks separately. Divide by the legal M counts, verify with an independent no-double recurrence, H's bounds, exhaustive small cases and both shuffle samples. Use the same machinery to count the distribution of which panels have a repeat, and compare the fraction of cases with only short-span opportunities to G. If the full split calculation exceeds 1,200 CPU seconds, report exact panels and retain H bounds for others. No changes to the test.

### Follow-up J — Match the opportunity, without changing calibration

Fixed 2026-12-14T05:45:15Z after D's long/short split. Conditional on exactly two distinct doubled ordered pairs in W2 and no other repeats in free spans, M factors across panels. Every other panel contributes zero. Draw 1,024 independent W2 multisets by direct shuffle rejection including its seam and this graph condition (arm matched, cases 0..1023, 10,000 attempts per case). Use the M ordering as negative and best of 256 as positive, testing both against the same 199 independent D references within case. Use independent labelled random exit orders rejected on early termination (arm stacks), with 100,000 attempts per draw. Check tiny spaces exhaustively, per-draw legality, predicted acceptance, and the complete W2 null distribution with 19,999 validation draws (arm validate, case 0). Report calls, two-sided 99% Hoeffding intervals and ties, no replacement of the primary batch. Also standardize D's conditional short-only and long rates to I's exact group weights, eliminating variation in the mix of opportunities. No new Eye inference.

### Follow-up K — Exact opportunity counts, including the matched stratum

Fixed 2026-12-14T05:47:31Z after I finished. Generalize its edge weight to count by number of eligible gaps. Distinguish number of offending types and number of doubled edges with no higher multiplicities in W2/W3. Require the no-gap coefficient to equal I and sums to equal the independent legal counts. Verify the first three binomial moments of offending types in both long panels against H's unrelated path-joining method, and gap histograms against tiny brute force and C. Give the exact M probability of J's conditioning event and compare with its shuffle acceptance. Cap at 1,200 CPU seconds for split panels. No new contrast on E.

### Follow-up L — How much power could a larger selector recover?

Fixed 2026-12-14T05:50:09Z after seeing six W3 positive graphs cap in A. Bound the mean number of calls lost versus F's oracle on the original 24 base graphs. For these six only draw 65,536 W3 trails per graph by W576 (arm precision, original case index). Simultaneously bracket every integer W3 score upper tail by two-sided binomial Chernoff inversion with Bonferroni .01 over all six times all possible integer thresholds. Convolve these bands with the exact independent companion scores from A. Integrate conservative lower and upper rejection probabilities over the minimum of 256 uniform upper quantiles. Intersect with the oracle ceiling. Check the inversion and integration on completed exact distributions with sharp and widened inputs. Give 99% simultaneous bounds conditional on the original graphs, not fresh screening or a change to any call.

### Follow-up M — Full packet replay

Fixed 2026-12-14T05:54:27Z. Rebuild E directly from trigrams.csv, rank and mask from scratch. Replay the 48 M shuffles and every seeded D draw in the primary trial by following last-departure pointers left by walks to the terminal tree. Check every trial receipt field and all span counts, including the first index at the maximum. Reconcile independently with the full reverse histogram. No new draws added to the test.

### Follow-up N — Chance of passing a fresh calibration

Fixed 2026-12-14T05:55:31Z. Combine D's independent 4,096 full-design graph estimates with I's exact probabilities for empty, only-short and any-long groups. Use binomial KL bounds valid for independent [0,1] variables conditional on group sample sizes. Bonferroni .01 for four two-sided conditional means and G's one-sided oracle upper bound. Propagate through the joint probability of ≥18/24 positive and ≤2/24 negative calls on separate fresh batches, and give the maximum possible average gain in positive detections. Check by binomial convolution versus formula and direct CDF inversion on endpoints. This is a forecast conditional on the M and D laws, not a significance test.

### Follow-up O — Resolve uncertainty in G's optimistic ceiling

Fixed 2026-12-14T05:58:25Z. Revisit the same incidence population with a two-ended priority search. Minimize the first offsets, using a lower bound from shortest walks to visit all missing pairs in any order. When one side consumes all copies before the opposite scan reaches the pair, charge the complementary offset immediately. Thus disjoint intervals are allowed. Search in increasing lower bound, then depth, merging identical states, and count the remaining trails when all first and last positions are known. Compare with exhaustive tiny counts, A and F including W2 and all controls, reuse D's short laws. Limit to 150,000 generated states per active long span and 1,000 CPU seconds per half of the population. For caps keep the interval from zero to one for perfect selection. Compare the oracle mean and 99% upper bound to G without changing earlier results. No new screening.

### Follow-up P — Certify fixed gaps inside the remaining caps

Fixed 2026-12-14T06:04:04Z after seeing short repeated intervals among O's 130 capped packets. For a type with first and last starts i and j, count trails of the middle from the first head through the last tail. Separately count outside trails after replacing the whole interval by one copy of this edge. If their product equals total support, every trail has the same middle multiset and thus the same gap. Remove such terms from the objective only and rerun O on the original graph and remaining targets with its unchanged 150,000-state limit. Prove the product counts a subset by unique expansion, audit on tiny graphs by literal middle multisets and compare against all 46 control and E spans with repeats. Update only the diagnostic ceiling interval. No change to calibration or the primary result.

### Follow-up Q — Close the last 12 sampled ceiling cases

Fixed 2026-12-14T06:05:19Z after P. Eleven unresolved active spans are W2 graphs with at most 5,237,760 trails. One is W3 with all repeats inside a small block whose ranks occur nowhere outside it. Seek a proper interval covering all repeated edges closed under rank occurrences. Its ranks force a single entry and exit, so contract it to one unique vertex, count outside support and multiply by the inner distribution. Apply A to the reduced or whole interval, with direct enumeration for ≤100,000 trails and a fallback of exhaustive labelled exit orders by mixed-radix branch recursion if A caps. Check the support identity and both directions of the block factorization on tiny graphs. Allow 500 CPU seconds for these cases. Report any remaining unresolved mass as an interval. Keep the original calls and calibration forecast unchanged.

</details>

## What was run

Run from the root with system Python 3.9.6, standard library only. Use `python3 -B scripts/work/W663/<file>.py` in the order below. Outputs are under `results/work/W663/`. Times are elapsed seconds in the recorded runs. Separate runs overlapped on at most two CPU processes. The framing and primary thresholds stayed fixed. All seeds use the SHA-256 convention above, with the three tiny random checks using arm audit and cases 0–2.

| Script | Receipt | Work | Seconds |
|---|---|---|---:|
| trial663 | census, trial | primary, tiny checks, 6,144 choices, 9,552 calibration references, 999 Eye references | 55.2 |
| exact663 | exact, conditional | A and C, compressed counting on E and 48 controls | 290.6 |
| reverse663 | reverse | B, backwards trail census | 282.0 |
| incidence663 | incidence | C, 19,999 + 4,096 M packets | 69.9 |
| power663 | bound, power | D, short-span ceiling and full-design simulation | 97.2 + 944.0 |
| policies663 | policies | E, four order policies, 32,768 independent 256-draw pools sampled from the exact table | 26.1 |
| tops663 | tops | F, complete top counts | 2.6 |
| population663 | population | G, ceiling with long-span ties | 272.1 |
| proof663 | proof | H, signed counting via fragments663 and marked663 | 22.9 |
| inc_exact663 | exact_incidence | I, allocation counts via hub663 | 137.5 |
| matched663 | matched | J, second D implementation on matched M graphs | 297.4 |
| countgaps663 | gap_counts | K, generating functions via hub663 and inc_exact663 | 228.0 |
| loss663 | loss | L, 393,216 W3 trails | 242.4 |
| replay663 | replay | M, all seeded choices and references | 42.9 |
| forecast663 | forecast | N, standardization and batch probability | 0.04 |
| priority663 | priority0, priority1, priority | O, independent optimum counts | 204.8 + 239.0 |
| rigid663 | rigid | P, fixed middle certificates | 23.9 |
| blocks663 | blocks | Q, twelve residual cases | 18.3 |

Run priority663 first with argument 0 and then 1 (even and odd cases, these two may overlap), finally without arguments to combine. For I and K the Python launcher set a process-local 1,200 CPU second limit using `resource.setrlimit(resource.RLIMIT_CPU, (1200,1200))` before running the script. The reported times omit development checks. During those checks a Fraction needed string conversion for JSON, signed inclusion-exclusion subtotals could be negative before summation, and K's moment weights required factorial denominators. These were fixed before using the affected counts. Each auxiliary script kept the originally specified statistic and checks. A 135.0 s replay with K's generalized code reproduced every non-timing field of I. Q's initial dispatch also tried recounting already resolved companion spans. I interrupted it during an unnecessary 95-billion-trail companion search and used P's verified companion counts, leaving 380 CPU seconds of the original 500 for the corrected run.

## Results

### One contrast, two gaps

There are 448 free cells and 429 within-span transitions. The 19 rows below use body clocks. Support counts distinct vertex strings, with parallel copies indistinguishable. Ranges give attainable extremes for the numerator before division by the span's edge count. An unvarying zero is also the exact normalized ceiling. All 17 supports ≤100,000 were explicitly traversed. W3 has no parallel directed edge, so every one of its trails scores zero. The singleton has one empty trail.

| Panel | Span | Support | Gaps | Sum range |
|---|---|---:|---:|---:|
| E1 | [24,52) | 24 | 0 | 0 |
| E1 | [77,98) | 1 | 0 | 0 |
| W1 | [24,28) | 1 | 0 | 0 |
| W1 | [56,59) | 1 | 0 | 0 |
| W1 | [86,102) | 2 | 0 | 0 |
| E2 | [24,33) | 1 | 0 | 0 |
| E2 | [61,64) | 1 | 0 | 0 |
| E2 | [96,117) | 3 | 0 | 0 |
| W2 | [24,101) | 1,387,968 | 2 | 11–131 |
| E3 | [24,62) | 288 | 0 | 0 |
| E3 | [90,136) | 570 | 0 | 0 |
| W3 | [24,123) | 92,759,007,168 | 0 | 0 |
| E4 | [24,56) | 8 | 0 | 0 |
| E4 | [107,118) | 1 | 0 | 0 |
| W4 | [24,33) | 1 | 0 | 0 |
| W4 | [66,67) | 1 | 0 | 0 |
| W4 | [110,119) | 1 | 0 | 0 |
| E5 | [24,32) | 1 | 0 | 0 |
| E5 | [100,113) | 2 | 0 | 0 |

W2's rank pair 34→25 starts at body clocks 25 and 53. Pair 62→13 starts at 34 and 65. Thus T = (28 + 31)/76 = 0.776316. The prespecified D sample had 611 scores at least this large, including 17 ties, giving **p = .612**. The complete upper tail is **831,417 / 1,387,968 = .599017**, including 21,371 ties. The mean numerator is 65.586. The exact 5% region starts at 112, with 62,588 trails. These are descriptive because calibration failed.

In Follow-up M, a separate parser rebuilt all 19 spans from CSV and the atlas. It replayed Fisher–Yates by index and kept the last visits of random walks instead of erasing loops as they formed. Every saved field matched across 49 trials, 16,695 D packets and 317,205 span draws, including the first maximizing index and every tie count. There was no language output.

### Calibration

| Arm | No gap | One or more | Calls | Required |
|---|---:|---:|---:|---:|
| First maximum of 256 | 13 | 11 | 9 | ≥18 |
| Ordinary M | 5 | 19 | 1 | ≤2 |

A packet without gaps always gives p = 1. Both eligible misses already reached their absolute maxima. On base 9 the maximum has mass 1/2, and the sampled p was .430. On base 18 the mass is 1,934/30,709 and the sampled p was .070. Even a perfect selector with fresh 199-reference banks would average 8.927 calls over these same 24 base graphs. There is no way to reach 18 on this batch. The different numbers of empty packets came from independent M draws before selection.

| Base with gaps | Sample p | At ceiling | Chance of call at ceiling |
|---:|---:|---|---:|
| 5 | 0.005 | no | 1 |
| 6 | 0.010 | no | 1 |
| 7 | 0.020 | no | 0.999982 |
| 8 | 0.020 | no | 1 |
| 9 | 0.430 | yes | 1.46581e-45 |
| 12 | 0.005 | no | 1 |
| 14 | 0.030 | no | 0.999766 |
| 15 | 0.005 | no | 1 |
| 16 | 0.040 | yes | 0.737261 |
| 18 | 0.070 | yes | 0.190265 |
| 22 | 0.005 | no | 1 |

<details>
<summary>Verification and diagnostic calculations</summary>

### Follow-ups A, B and F — Independent checks of the scores and ceilings

D uses W576's Wilson sampler from `scripts/lag4_isomorph_precision.py`. Each nonterminal vertex reserves its last outgoing arc for a tree pointing to the terminal. Uniform choices of labelled tree and remaining orders give uniform labelled trails. Every vertex string represents the same product of edge-multiplicity factorials. W576's audit checked 513 tiny graphs including 450 with parallel edges, 29,115 labelled orders, 21,423 valid orders and 1,533 vertex strings. Three parallel-edge sampler checks gave 4,855–5,150 draws per string against 5,000 expected. The primary draws preserve endpoints, transitions and counts. All primary scores were recomputed by radix-coded first and last hits. The witness in census.json also shows a distinct attainable W2 sum of 72. A third use contributes a second gap, even though the sum telescopes.

* A counts each cut after the first copy and before the last copy once. Given the unused multiset, the number of such open edges is known. Each distinct next rank contributes one branch. Residual balance and the initial rank determine the current rank. The packed polynomial counts suffix scores, with each coefficient bounded by total trail count. W2 used 207,520 memoized branching states. The 17 small Eye spans contributed another 907 literal trails in total.
* B works backwards from the last rank, with no memoization. It matched A in **all 117 score bins** and found 3,432 distinct gap pairs. Both checked 384 tiny ternary strings against direct enumeration. The two W2 means are 35.835 and 29.751, with correlation −.02767. Ranges are 6–66 and 5–66. The joint minimum (6,5) has 4,848 trails. Only (65,66) and (66,65) achieve 131, each with 672 trails. `reverse.json` includes both extremal paths. The normalized ceiling is 131/76.
* F uses the identity that each gap sum equals the number of edges minus one, less the offsets to the first occurrence from each end. Search both ends until every repeated pair has appeared on both sides, bounding unpaid offsets by graph distances. Count connected middle completions by a reduced out-Laplacian determinant times exit factorials divided by parallel factorials. For r repeated types on m edges, any two disjoint first-to-last intervals contribute at most m−2 together, so a score strictly above r(m−1)−m excludes all such competitors. Otherwise a search limited to common cuts can be inconclusive. F resolved every original active span, including 6 positive and 11 negative W3 graphs beyond A's cap. It agreed wherever A finished and on 720 tiny cases, leaving 48 tiny cases to direct counting. G's degree-one contraction matched all 931 support counts checked.

### Follow-ups C and E — Sensitivity on the fixed W2 graph

For a selection score with cumulative probabilities L just below a level and H through it, the chance that the first maximum of k draws lands there is Hᵏ−Lᵏ. Within that level the winner retains the conditional D law. If its sum has inclusive tail q, the call probability with B references is the binomial probability of at most (B+1)/20−1 exceedances **including ties**. This gives the following probabilities for maximizing the sum.

| Draws k | Exact reference | 199 references | 999 references |
|---:|---:|---:|---:|
| 1 | 0.045093 | 0.047820 | 0.047855 |
| 2 | 0.088153 | 0.093121 | 0.093371 |
| 4 | 0.168535 | 0.176732 | 0.177848 |
| 8 | 0.308666 | 0.319517 | 0.323491 |
| 16 | 0.522058 | 0.529758 | 0.540791 |
| 32 | 0.771571 | 0.765824 | 0.786319 |
| 64 | 0.947820 | 0.932961 | 0.951951 |
| 128 | 0.997277 | 0.991485 | 0.997205 |
| 256 | 0.999993 | 0.999553 | 0.999984 |
| perfect | 1.000000 | 1.000000 | 1.000000 |

At k = 256, only 21.96% of winners reach the absolute maximum. Nearly all clear the test. The four post hoc policies below keep the same detector. The last column gives the first **listed** k for which P(sum ≤59) falls below .0125. No monotonicity assumption or discovery claim is made across this grid.

| Maximized | Power, 199 | Power, 999 | P(sum ≤59) at k=256 | First k |
|---|---:|---:|---:|---:|
| Sum | .99955 | .99998 | 3.88 × 10⁻⁹⁸ | 8 |
| Shorter gap | .99741 | .99929 | 1.25 × 10⁻³⁶ | 16 |
| Only 34→25 | .33702 | .34141 | 3.08 × 10⁻³² | 16 |
| Only 62→13 | .34368 | .34853 | 2.35 × 10⁻¹³ | 32 |

The chosen sum can be well above 59 yet short of the exact threshold of 112. Optimizing just one pair illustrates this distinction. Forty exhaustive small tie checks passed. Direct table sampling gave exact-reference powers 1.0000, .9992, .3259 and .3318 at k = 256, all within .006 of the analytic values. All four simulated low-score counts were zero.


### Follow-ups C, D, G and N — Calibration across fresh shuffles

C found 13,600/19,999 packets with at least one gap (.68003), compared with 2,802/4,096 by direct shuffle rejection (.68408). The two estimates at each span differ by at most .00987, with the largest difference in W2. Both sets of 19 counts are in `incidence.json`. The first sample gives a one-sided 99% Hoeffding upper bound of .69076 for eligibility, hence .35144 for reaching 18/24 even with perfect detection whenever eligible. Exact counting below improves that result.

Follow-up D granted every packet with a repeat in W2 or W3 perfect detection. Of the 3,030 eligible packets remaining, 832 had constant total, 1,545 varied but put more than 5% of the mass at the top, and 653 had a smaller or equal top mass. This gave a ceiling estimate of .56118 with exact references and .55986 with 199 references. Its one-sided 99% bound is .57059, giving at most .05554 for reaching 18/24. G then counted long-span maxima too, treating **962 unresolved packets as certain detections**. These were interim bounds. Follow-ups O–Q below resolve all 962 caps.

| Gaps | Packets | Unresolved | Exact-reference ceiling | 199-reference ceiling |
|---:|---:|---:|---:|---:|
| 0 | 6,399 | 0 | 0.00000 | 0.00000 |
| 1 | 7,291 | 181 | 0.68633 | 0.67928 |
| 2 | 4,151 | 311 | 0.92821 | 0.92513 |
| 3 | 1,577 | 291 | 0.98732 | 0.98536 |
| 4 | 456 | 139 | 0.99781 | 0.99781 |
| 5 | 102 | 30 | 1.00000 | 1.00000 |
| 6 | 18 | 8 | 1.00000 | 1.00000 |
| 7 | 4 | 2 | 1.00000 | 1.00000 |
| 8 | 1 | 0 | 1.00000 | 1.00000 |

G's corresponding averages were .54973 and .54637. The latter gives a one-sided 99% upper bound of .55710 for perfect selection with 199 references, implying at most .04228 probability of 18 or more calls. The bound includes all unresolved cases.

Follow-up D's independent 4,096-graph experiment gave 2,305 literal positive calls and 93 negative calls. To average over splits of a 455-draw bank, fix a possible winning level with m ties and g draws at or above it. With j tied winners in the plant bank and all other plants lower, there are C(m,j) C(455−g,256−j) choices, and g−j must be at most 9. Divide the sum by C(455,256). For a negative, use one of 200 draws as candidate. All 1,485 tiny tie checks agreed. Separate 99% Hoeffding intervals on the resulting raw means were .53673–.58759 around .56216 for positives and .00135–.05222 around .02679 for negatives.

| Opportunity | Exact M share | D packets | Positive calls, averaged | Negative calls, averaged |
|---|---:|---:|---:|---:|
| None | .31459 | 1,218 | 0 | 0 |
| Only short spans | .15253 | 629 | .18950 | .00751 |
| At least one in W2 or W3 | .53288 | 2,249 | .97083 | .04668 |

The fresh simulation drew a higher fraction of long-span opportunities than expected. Using the exact shares gives **.54624 detection and .02602 false calls** per packet. N applies separate Chernoff bounds for independent values in [0,1] conditional on each group size, plus G's Hoeffding bound, allocating .01 over nine one-sided bounds. Simultaneous 99% intervals are [.53016,.55941] and [.01720,.03888], rounded. Perfect selection can add at most .02926 to the population detection rate under these bounds.

For fresh independent groups of 24, the fitted batch probabilities are .03360 for ≥18 positives and .97629 for ≤2 negatives. The chance of meeting both is **3.28% (99% interval 2.20%–4.40%)** under these sampling laws. Explicit repeated Bernoulli convolution and inversion agreed. These probabilities describe calibration alone.

### Follow-ups H, I and K — Why opportunities run out

The exact mean is 1.14539 eligible gaps per shuffled packet. The probability of any is **.685413585**. Even calling every eligible packet gives at most .33070 probability of ≥18/24. The largest difference between the exact and sampled proportions in the table is .01370. Full coefficients for every panel are in `gap_counts.json`.

| Gaps | Exact M | C, 19,999 | C direct, 4,096 |
|---:|---:|---:|---:|
| 0 | 0.314586 | 0.319966 | 0.315918 |
| 1 | 0.367409 | 0.364568 | 0.381104 |
| 2 | 0.210859 | 0.207560 | 0.202393 |
| 3 | 0.079319 | 0.078854 | 0.073486 |
| 4 | 0.022010 | 0.022801 | 0.021240 |
| 5 | 0.004807 | 0.005100 | 0.004150 |
| ≥6 | 0.001010 | 0.001150 | 0.001709 |

| Panel | H upper bound | I exact P(any) | Allocation classes |
|---|---:|---:|---:|
| E1 | 0.115718 | 0.104334 | 1,394 |
| W1 | 0.024174 | 0.023913 | 68 |
| E2 | 0.018484 | 0.017092 | 638 |
| W2 | 0.262788 | 0.262619 | 1 |
| E3 | 0.192644 | 0.161106 | 156,442 |
| W3 | 0.367509 | 0.366514 | 1 |
| E4 | 0.050608 | 0.048260 | 74 |
| W4 | 0.005202 | 0.004558 | 44 |
| E5 | 0.013966 | 0.013897 | 10 |

#### Counting arguments and controls

**H, independent bound.** For a split panel, inclusion-exclusion on equal neighboring cells gives contiguous blocks of sizes 1 to 4, since no rank occurs more than four times. Each forced join contributes a minus sign. A marked fixed seam forces a prefix or suffix, with an extra connected case if the full span links equal boundary ranks. For a prescribed set of blocks assign ranks subject to their multiplicities, then permute remaining cells. This counts the denominator exactly. For a numerator upper bound, pin two disjoint identical transitions in one span. Drop comparisons incident on those four cells and the fixed seams, count the remaining no-double fragments and sum over choices. Equal ordered pairs cannot overlap by one cell without a double.

For W2 and W3 let R be the number of ordered pair types occurring at least twice. Use the first three sums of C(R,j) with alternating signs. For any one type occurring m times, the indicator m≥2 equals the sum over j≥2 of C(m,j)(−1)ʲ(j−1). Count choices of these marked arcs by joining arrivals to departures into open paths. In the prefix of this calculation, contract selected same-rank bonds to enforce no doubles by inclusion-exclusion. Such contractions preserve all non-loop transition counts. At a vertex with i incoming and o outgoing marked arcs there are C(i,l)C(o,l)l! ways to make l joins before excluding cycles. In cycle inclusion-exclusion, covers sharing a vertex cancel by switching continuations. With at most three distinct non-loop types, only one vertex-simple directed cycle can remain in a cover. Permute the resulting paths and singletons, excluding a first block beginning at the forbidden rank, then divide out marking multiplicities. This gave bounds [.259542,.262788] for W2 and [.355584,.367509] for W3. Panel independence gives .703077 overall as an upper bound and .40132 for reaching 18/24, rounded up. Checks covered 100 split cases and 84 single-span moments.

**I and K, exact counts.** Within each panel allocate all copies of each rank to the free spans. Group identical span multiplicity profiles, retaining the counts of both forbidden boundary ranks and whether they coincide. Count possible allocations with their multiplicities. Products of admissible word counts then give each allocation's weight. A second recursion chooses the next rank from multiplicity classes, distinguishing the rank forbidden at the last cell. Its legal-word denominators agree with H on every panel.

For a span with counts cᵢ, mark arcs to give a transition of multiplicity m a desired weight wₘ. Put P(z) = Σ wₘ zᵐ/m! through degree four. For each distinct ordered pair use marking series exp(−z)P(z), and for a loop use exp(−z). Summing over subsets of the m occurrences gives exactly wₘ by the binomial theorem. For no repeats P = 1+z. For gap counts take w₀ = 1 and wₘ = tᵐ⁻¹ for m≥1. For the other two histograms use t for every m≥2, or only for m=2 and forbid m>2. K evaluates at t divisible by 24 and larger than the total number of legal words, so digits of the integer result recover the whole histogram without carries.

Here is how the labelled counts are evaluated in `hub663.py`.

* With marked multiplicities J, in-counts Iᵢ, out-counts Oᵢ and B = Σ cᵢ − Σ Jᵢⱼ, add a hub with cᵢ−Iᵢ arcs to i and cᵢ−Oᵢ arcs back. A tour from the hub splits into B blocks of marked arcs or singleton cells. Before marking weights its count is det(diag(c)−J) B! times the product of (cᵢ−1)! / [(cᵢ−Iᵢ)! (cᵢ−Oᵢ)!], with the marked factorials absorbed in the series. B must be positive.
* To subtract a forbidden first rank L, replace B! by (c_L−I_L)(B−1)!. Reverse for the last rank. For their intersection close the last rank to the first by one special arc. Count tours rooted at that arc with B−1 remaining breaks, giving (B−2)! for B≥2 and the adjusted determinant and arc counts. If B=1 use the tree minor deleting the first rank, with no hub.
* Introduce zᵢⱼ = xᵢ yⱼ. Off the diagonal the log marking series has only powers 2,3,4, each summed over all i,j by (Σ xᵢᑫ)(Σ yⱼᑫ). Correct the diagonal by 1/P. In the determinant, marking an entry Jᵢⱼ differentiates its series by z d/dz. A determinant term uses that entry at most once. The result is a diagonal plus one outer product per power and possibly the closing arc. Track used row and column powers by masks, including permutation signs. Match the powers of the two exponential factors, then sum the local incoming and outgoing counts. This avoids iterating through all directed count matrices.

The zero-gap terms match I for every panel. The unrestricted gap counts sum to all legal words. K's type histograms reproduce H's first three binomial moments exactly for both long spans. The two-only histograms intentionally omit higher multiplicities. Audits covered 589 one-span cases, 100 split cases and 60 polynomial comparisons against exhaustive words.

### Follow-up J results — Matching the two actual opportunities

Under M, W2 alone has probability .031890 of two gaps and .031509 of two distinct doubled pairs with no higher multiplicities. Requiring no eligible gap in any other span reduces the latter to .013443. This is a retrospective conditioning event, **not an Eye p-value**. Including rejection of doubles and the fixed seam, the exact acceptance probability per unrestricted W2 shuffle is .014073 versus 1,024/74,777 = .013694 observed.

For a separate D implementation, a mixed-radix integer specifies a succession of choices among remaining labelled exits. Every complete trail has one such ordinal, and early stops are rejected. Exhaustive checks on 162 graphs covered 22,248 ordinals. On the Eye graph, 19,999 validation trails required 611,229 orders versus 611,905 expected. The largest empirical CDF difference from the exact sum law was .00457. Matched controls required 7,922,341 orders versus 7,940,670 expected.

| Conditional arm | Calls | Rate | Separate 99% Hoeffding interval | At least one tie |
|---|---:|---:|---:|---:|
| Best of 256 | 1,015/1,024 | .99121 | [.94035,1] | 288 |
| Original matched shuffle | 55/1,024 | .05371 | [.00285,.10458] | 894 |

Conditional on endpoints and directed counts, an M ordering is uniform over D because the rest of the panel and all seams remain legal. This makes the unselected M draw a matched negative. Both arms share references within case. This conditioned experiment measures sensitivity where pairs can actually recur. The unconditioned screen governs the verdict.

### Follow-up L results — Selection loss on the 24 positive graphs

The 18 complete conditional laws contribute 2.92537 expected calls. For the other six, 685 simultaneous W3 tail bounds use the Bernoulli relative entropy inequality with log(2 × 685/.01). Each bound is averaged over the exact companion histogram. For ordered scores from high to low, let [lᵢ,uᵢ] bracket the cumulative mass through level i. Draw the smallest of 256 uniform quantiles. If it is at most lᵢ the selected upper tail is at most uᵢ. If it exceeds uᵢ₋₁ the selected tail is at least lᵢ. Integrating the decreasing binomial call function between these steps gave the bounds below. Sharp and widened bands passed 10 checks on solved distributions.

| Base | Lower | Upper |
|---:|---:|---:|
| 5 | 0.999425 | 0.999911 |
| 7 | 0.996781 | 0.999781 |
| 8 | 0.998551 | 0.999909 |
| 12 | 0.999373 | 0.999924 |
| 15 | 0.999461 | 0.999876 |
| 22 | 0.998630 | 0.999915 |

Thus the 256-draw procedure averages **8.91759–8.92469** calls with 99% simultaneous confidence on these fixed graphs. Perfect selection averages 8.92727. The possible gain is under .01 expected calls. This bound concerns expectations over fresh selection and reference banks.

### Follow-ups O, P and Q — Closing the sampled ceiling calculation

* O replaces F's shortest-distance sum by a bound that accounts for the order of the missing edges. With r waiting, taking d steps to the next required edge adds at least rd + r−1 offset units before recursing on the other r−1. Minimize over the next edge, disregarding arc depletion in this bound only. If the last copy is used at offset i on one end before the opposite end sees that type, its opposite offset must be m−1−i. A deterministic side choice gives each trail one trace. Merge states with identical remaining arcs, scan positions, missing sets, offsets and priority, counting prefix multiplicity. Stop when every unfinished state's lower bound exceeds the optimum. O checked 768 tiny cases and 46 original active spans, then processed 20,508,617 states, leaving 130 packet caps. Its bounds on the sample average were [.539737,.546237], with a one-sided 99% population upper bound .55697.
* For edge u→v, P replaces everything from its first through last occurrence by a single u→v. The outside has exactly one such arc. Replacing it by u→v, any admissible middle from v to u, and u→v reconstructs a unique full trail. The inverse cuts at first and last occurrences, even with more copies in between. The support product therefore counts exactly the trails with that middle multiset. If it equals full support, the gap contribution is fixed. Dropping only those terms from O resolved 118 more cases, including 38 constant totals. The interval became [.543261,.543861]. All 768 tiny and 46 full comparison cases passed.
* Q expanded the smallest contiguous block covering repeated arcs until none of its ranks appeared outside. There is only one entry and one exit, with an endpoint substituting for either absent crossing. The fixed edge counts force the entire block to remain contiguous. This gives independent choices of inside and contracted outside trails. All 1,536 tiny tests agreed, including 786 proper blocks. Nine remaining components used explicit traversal and three used A. In W3 case 16504 a seven-cell block has two legal strings and 17,800,833,024 outside trails. Their product recovers all 35,601,666,048 strings. The twelve outstanding cases all finished without the fallback.

All **19,999 sample ceilings** are now resolved. There were 6,399 packets without gaps, 871 more with a fixed score despite having gaps, and 12,729 with variation. With exact references 10,938/19,999 (.54693) could pass. With 199 references the oracle call probability averaged **.54356**. The one-sided 99% Hoeffding upper bound is .55430, giving at most .03988 chance of ≥18/24 positives under perfect selection. This is a separate estimate from N's .54624 for best-of-256, which used different graphs. Their small reversal is within sampling uncertainty. On a given graph perfect selection cannot reduce power. The diagnostic confidence statements are separate except where simultaneous coverage is specified.

</details>

## Limits

Only ordered pairs entirely inside one maximal free span count. The statistic depends on first and last starts, so it cannot distinguish different internal spacing with the same extremes. D fixes endpoints and all transitions. It says nothing about a maker choosing **which** pairs repeat, avoiding repeats altogether, placing repeats across masked regions or enforcing a different spacing criterion. The two gaps come from one panel. The calibration model and all conditional diagnostics use these published masks and multisets. There is no held-out panel or cipher identification.

The full score distributions for 17 large W3 control graphs remain UNKNOWN beyond A's cap. Their exact ceilings and the bounds on positive-selection loss do not require those full distributions. The Eye distribution itself is complete. Further D draws, larger plant banks or more computation on the same Eye spans cannot supply another observed gap or change the failed calibration. That exhausts the fixed question before the full hour. No plaintext, decryption, fitted key, gate or follow-up Eye run was attempted.

## Next

No further run on these spans. A future study with independently specified comparable spans and more repeated pairs could use the opportunity-matched test as its primary calibration (about 10 CPU minutes for a 1,024-packet pilot after framing). This would require new data or a different question.

WORK_SUMMARY id=W663 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=50
