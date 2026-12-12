# W559 — Measure the depth of last-departure trees (Codex worker, GPT-6, 2026-12-12T15:57:51Z–2026-12-12T16:52:08Z UTC)

## Result

The last departures in the nine suffixes averaged 9.875 steps to the terminal sign.
The lower tails were .400 under directed-pair-preserving trails and .527 under head-fixed shuffles. Four panels beat their trail medians, short of seven.
All 24 shallow-tree controls and one of 24 random controls passed. Exact enumeration confirmed the conditional tail at .40414.
There is no evidence here of a general preference for short final routes. Weaker or partial ordering remains possible, and this test supplies no reading.

## Test as fixed before running

Recorded 2026-12-12T15:59:05Z.

Batch 27 E only. Match messages.json rows and physical glyphs to corpus.triangles and trigrams.csv independently, drop raw index 0, rank ascending, check head 66 and lengths in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Use body [24,end) only. Earlier all-panel structure and lengths are known. No reserved test, decryption or key fit. Targeted IDEAS and research-map searches for Euler, last exit/departure and arborescence found prior lag-four Euler controls in IDEAS but no matching depth test. I2295-4 discusses gaps. W089 ranks text on Euler alternatives. Here the last exits themselves are scored.

For each distinct suffix sign except the terminal sign (including its earlier visits in the exemption), follow the successor of its final occurrence to the root. Last occurrence times strictly increase. Primary calculation uses forward overwrites and breadth-first distances from root on reversed arcs. Check every score by reverse scan and pointer walks. One endpoint, pooled sum of depths divided by pooled nonroot count. Two inclusive plus-one lower tails, Holm .05 across the two (smaller ≤.025 and larger ≤.05), AND ≥7 strict panel wins against corresponding Euler medians. No leave-one-out selection. Report signs relative to each null pooled median after each omission, changed interior cells, distinct trails and depth variability by panel.

Use 999 independent packets per null. W533/W372 Wilson uniform Euler trails preserve suffix endpoints and directed pair counts per panel with replacement and no change floor. N1 uniformly shuffles body positions 1 onward within each panel, rejecting any adjacent double including joins, then slices at 24 and recomputes denominator. Batch 27 Random seeds are big-endian SHA256 of W559|arm|case. Panel order within replicate, replicate order within arm. Control i=0..23 cycles EN early, EN late, FI early, FI late W533 development bands. Use W533 proposals with W559 source seed as salt, same head/delay and support rules, no twins. Each panel keeps the shallowest of 64 independent Euler draws (first tie) for positive and first draw for paired negative. Independent Euler and N1 banks of 199 per packet per arm. Require ≥18 positive and ≤2 negative calls before interpreting Eyes. Check exact distinct-trail means against exhaustive last-edge choices weighted by multiplicity on tiny open, closed and parallel-edge walks, plus 4096 draws per fixture within 6 standard errors (constant laws exact). Failed calibration, caps or discrepancies give UNCLEAR. Calibrated pass of both tails and breadth gives SIGNAL, otherwise NOTHING in this scope.

### Follow-up A — How much can ordering change?

Fixed 2026-12-12T16:00:34Z, before Eye scoring.

Compute the count of labelled last-exit trees by the terminal cofactor of the directed out-Laplacian with fraction-free elimination. Verify it by exhaustive walks on the tiny fixtures after correcting for outgoing factorials and parallel copies. Count distinct trails too. Find the exact minimum possible sum via reverse breadth-first distances on all directed pairs. Count all trees attaining it by multiplying numbers of distance-decreasing exits. Construct one attaining trail per panel and verify endpoints, pairs and depths. Compare observed slack and Euler minima as diagnostics only. A positive slack disproves literal shortest routing in that panel. Check exhaustive scores for each panel if the product of nonroot outdegrees is ≤10 million. Larger products will require a separate algorithm. This check cannot substitute for either primary contrast.

### Follow-up B — Exact conditional law

Fixed 2026-12-12T16:03:20Z after primary ranks and cofactor sizes.

Check the entire Euler law, including W1's low empirical rank, with exact integer histograms of labelled rooted trees. Contract forced edges and enumerate connected assignments with cycle rejection. Require count and minimum multiplicity agreement with A, the same observed scores by a separate implementation and exact agreement with small exhaustive histograms. Convolve panel histograms as integers for the pooled inclusive lower tail, both overall and after each omission. Report the nine individual tails with Holm .05 as descriptive checks only. Also compute exact probability that the minimum of k independent uniform Euler alternatives per panel scores at least as deep as observed in the pool, for k=1,2,4,8,16,32,64. This is a fixed sensitivity calculation for independent best-of-k selection, with no new Eye signal criterion. If the largest enumeration threatens the time budget, label its law and the pooled exact calculation UNKNOWN and keep the original test. No new framing.

### Follow-up C — Power on these exact transition tables

Fixed 2026-12-12T16:06:04Z while enumerating B.

Conditional on the original 999+999 reference rows, compute the largest pooled integer total passing both Holm contrasts (denominator fixed to 489 for endpoint-preserving trails). Reproduce both banks from seed and require all published summaries to agree. Reference rows remain valid across rearrangements since both null laws are invariant. Use exact per-panel tree distributions from B to propagate the joint law of total and count strictly below those fixed Euler medians. Report probabilities of passing both tails alone, breadth alone, and all three together for best-of-k at each panel (B grid), and for uniform random subsets of m=0..9 panels optimized at k=64 with all others random. This averages over subset choice, without selecting specific panels. Distinguish sensitivity from the observed Eye test. Use integer polynomial products with either exact weights or bounded probability truncation (<1e-12 absolute accumulated error). Verify against independent simulation with 100,000 packets per setting, within six standard errors plus .0001. No new positive criterion.

### Follow-up D — Separate endpoint effects from pair effects

Fixed 2026-12-12T16:08:24Z before new nulls.

N1 can move the terminal sign and change the observed suffix inventory. Bridge to Euler by preserving the whole prefix and suffix histogram, first letting both suffix endpoints move (no double at the join), then fixing both endpoints. Use 9,999 independent draws per panel and arm, inclusive plus-one pooled lower ranks and per-panel means. Repeat N1 independently at the same size. This diagnoses the conditioning steps only. Check each arm against a second sampler, 1,999 draws with independent streams. Verify on exhaustive small multisets with repeated endpoints. Require agreement of pooled CDF at observed score within six pooled binomial standard errors plus .002 and of pooled means within six combined standard errors. No new test for SIGNAL. Seed each stream by W559|bridge-<method>-<arm>|<panel index>, panels from zero, draws nested within panel.

D sampler detail. Main draws use Fisher–Yates rejection. Independent draws insert one sign type at a time into gaps. Weight choices of occupied bad gaps (equal neighbours), good gaps and new run compositions by the number of internally double-free completions. Reject external joins last. Verify all multiplicities of selected tiny gap constructions against enumeration and compare accepted spaces, including equal exterior anchors.

### Follow-up E — Independent audit of every tree mean

Fixed 2026-12-12T16:11:01Z before path counts.

A cofactor check on number of trees would miss wrong depth accounting. Independently enumerate simple paths to the terminal on the original directed graph. For a fixed path the complementary principal minor counts completions, since every path vertex can be treated as an absorbing sink for the other vertices. Sum by length for each starting sign. Require the total multiplicity at each start to equal the tree count and the sum of first moments over starts to agree exactly with B. Preserve forced and variable depth counts. Verify this formula on the six tiny graphs too. Use at most 2 million distinct simple paths per panel, otherwise report that independent moment UNKNOWN. This checks arithmetic only.

### Follow-up F — Local preference instead of global minimization

Fixed 2026-12-12T16:13:42Z before counting preferred Eye exits.

The best-of-64 control sees a whole tree. A weaker mechanism may favor each exit that shortens directed graph distance to the root by one, subject to still forming a tree. Test sensitivity to fixed weights 1 (uniform), 2 and 4 for each such edge, all others weight 1. No parameter fit. Compute the exact generating polynomial by a weighted cofactor per panel, with coefficient of z^j counting trees having j preferred exits. Check total and leading terms against A and full distributions on tiny cases. Report pooled preferred counts and expectations, and the probability of at most the observed count under each weighted law. The local observation is exploratory, without changing primary criteria or awarding a signal. To test how well the original depth rule sees these mechanisms, draw 9,999 weighted trees per panel per weight by Wilson, score by the same frozen banks as C, and verify means of preferred counts to six standard errors against the polynomial. Use W559|local-<weight>|<panel index>, panels from zero. Require exact agreement with 24 small exhaustive tree laws (first 24 distinct directed tables in lexicographic ternary length-8 walks with no doubles, all 3 signs, variable preferred count), including weighted counts. A failed check invalidates this diagnostic only.

### Follow-up G — Grouped moment for E3

Fixed 2026-12-12T16:19:01Z after E3 exceeded E's path cap.

E's literal path audit remains capped on E3. Try a different moment calculation without listing those paths. Work on the reduced graph, retaining multiplicity and length sums for parallel steps. Group partial paths by visited branching set and final vertex in the reversed graph. Merge counts and lengths before extending. All paths in a group have the same complementary determinant. Recover the full first moment by accounting for attached single-exit chains. Check against all tiny cases and W2, then require exact agreement with B on E3. This is a separate arithmetic check, with no change to the Eye test. Use layers and discard completed layers. Stop at 500,000 states in any single layer or 20 minutes for this audit.

## What was run

From the repository root, use `python3 -B scripts/work/W559/<file>.py <argument>` (PATH Python 3.9.6, standard library). Results go to [results/work/W559](../../results/work/W559/). Order of operations and wall seconds from monotonic timers, including checks where measured.

1. `screen controls` (136.14 s, controls.json), then `screen eyes` (13.44 s, eyes.json). Arm names tiny, source, select, then positive/negative/eyes suffixed -Euler or -N1. Case 0 for Eyes. W533 uses its own W372 substreams inside each source salt. Select draws 64 trails before moving to the next panel. No rejection of unchanged or repeated trails. Control letters come from the W533 development windows of the repository's PG5186/PG7000, runos XVII–XX and XXI–XXV. W533 independent encoder, book crosscheck and packet shape checks passed.
2. `minimum` (116.96 s, minimum.json). For B run `sh scripts/work/W559/build.sh`, then `exact small` (75.33 s, small.json, eight panels and tiny cases), `exact large` (E3 only, 2,669.15 s, large.json). The Apple clang++ 21 launcher reported a blocked external xcrun cache write on its version check. The build uses the installed compiler directly, -O3 -std=c++17, with temp, cache and executable under generated/work_W559. No installed dependencies or committed binaries.
3. `power banks` (14.09 s, banks.json) reconstructs the original reference banks. Run `power compute` after both B files exist (67.72 s, power.json).
4. `bridge reject`, `bridge insert`, `bridge verify` for D. At most two compute processes together. No prior answer files or fitted solver used.
5. `paths` (296.02 s, paths.json), then `paths verify` after B. For E3 run `grouped` (14.70 s, grouped.json), then `grouped verify` after B.
6. `local` (49.91 s for the complete run, local.json). The first run overflowed during conversion of the weight-4 pooled second moment to float. Replaced that variance computation with an exact integer numerator over the squared normalizer and reran unchanged seeds. Weight-1 and weight-2 results reproduced.
7. `check_power` compared all C mixtures, ties and thresholds on two-point panel laws with exact rational binomial recursions. This regression passed.

## Results

### Calibration and fixed test

Six exhaustive trail fixtures had 1, 4, 6, 30, 180 and 360 distinct paths. Their exact mean summed depths were 6, 2.75, 2.5, 5.2, 4.8667 and 7.2. Wilson samples gave 6, 2.7422, 2.4780, 5.1812, 4.8765 and 7.1785. All exact histograms matched after normalization. Wilson samples labelled last exits uniformly because every rooted tree has the same product of outgoing choice denominators. Each tree allows the same number of outgoing orders with its chosen exits last. Every vertex string corresponds to the same product of parallel-edge factorials.

All 24 positives won on all nine panels, with both p-values .005 in every case. Pooled scores ranged from 5.70 to 6.85. Only negative case 9 (EN XXI–XXV) passed, with 8 wins and tails .020 and .035. The other 23 missed. This qualifies the test at the planted dose.

The Eyes give **4,829 / 489 = 9.87526** over 811 suffix cells. Of 999 draws, 399 Euler and 526 N1 scores were at or below it. The respective medians were 10.0900 and 9.8239. Raw p = .400 and .527, both Holm-adjusted .800. Four panels beat the Euler median. The lower-tail and breadth conditions both failed. Exact rational comparisons agreed with a separate cross-product recount of ranks and leave-one-out signs. No plaintext outputs.

|Panel|Cells|Nonroots|Depth sum|Euler median sum|Mean cells moved (range)|Distinct trails / sums|Omit Euler / N1|
|---|---:|---:|---:|---:|---:|---:|:---:|
|E1|74|45|342|356|67.5 (52–72)|999 / 371|− / +|
|W1|78|47|318|443|69.7 (54–74)|999 / 330|+ / +|
|E2|93|54|637|532|81.6 (63–86)|999 / 418|− / −|
|W2|77|52|578|573|66.6 (36–72)|998 / 391|− / −|
|E3|112|62|687|685|105.1 (87–109)|999 / 461|− / −|
|W3|99|62|840|676|92.5 (68–97)|999 / 476|− / −|
|E4|94|53|567|487|87.3 (71–92)|999 / 402|− / −|
|W4|95|59|428|558|85.2 (61–90)|999 / 425|+ / +|
|E5|89|55|432|508|80.3 (60–85)|999 / 402|− / +|

Minus means the remaining packet lies below its corresponding null median. Dropping W1 or W4 reverses the Euler sign. All Euler draws kept the two endpoints fixed, leaving cells minus two movable. The one repeated W2 draw was counted.

### Follow-up A and B calculations

A shortest path to the root decreases graph distance by one at every step. Choosing any such exit independently at every nonroot attains all minima simultaneously. Conversely, a minimum total requires this property everywhere. The product of decreasing-exit multiplicities therefore counts all optimal labelled trees. The witness walks in minimum.json achieve those minima with every directed count intact. Every observed total is above minimum, by 49–472. Even the shallowest of the 999 Euler draws per panel missed its own graph minimum.

The cofactor counts trees with parallel exits distinguished. To obtain distinct trails, multiply by the factorial of the root outdegree and by (outdegree − 1)! for every nonroot, then divide by the product of pair-count factorials. W2 alone fell under the 10-million direct assignment limit. Its 3,538,944 assignments gave 115,664 trees and 1,387,968 distinct trails.

For B, collapse each one-exit path to its first branching vertex or the root. Charge the fixed lengths immediately. For each remaining vertex, assign edges one at a time. Follow the proposed parent through already assigned arcs. Returning to the assigning vertex would close a cycle, so discard that choice. Otherwise add the accumulated length times the size of the attaching component and transfer that mass to the new parent. Undo on backtracking. Every component has exactly one unassigned root. Thus each legal tree contributes once, including parallel choices, and its final cost sums the distances of all original vertices. Choosing an order by principal minor sizes only changes runtime. The number of valid partial assignments is the principal minor on assigned vertices since every unassigned vertex acts as a sink. Exact histograms retain gaps.

|Panel|Labelled trees|Optimal trees|Minimum|Exact mean|Median|P(≤ observed)|P(≤ observed) omitting panel|
|---|---:|---:|---:|---:|---:|---:|---:|
|E1|3,628,038|16|162|368.66|355|.4567|.4300|
|W1|7,833,000|32|269|455.49|446|.0250|.5538|
|E2|680,823,176|64|279|542.21|536|.7782|.2956|
|W2|115,664|8|399|593.75|566|.5471|.4167|
|E3|60,414,309,936|24|376|697.14|681|.5182|.4068|
|W3|107,359,962|32|368|686.36|668|.8364|.2290|
|E4|1,318,708,392|4|221|497.23|488|.7298|.3228|
|W4|70,799,216|32|299|570.04|553|.1216|.5604|
|E5|60,551,241|24|260|519.98|508|.2579|.4991|

All 62,664,128,625 labelled trees across the nine enumerations are accounted for. The integer convolution gives **.4041431121** at 4,829 (mean 4,930.85, median 4,918, attainable minimum 2,633). The exact median wins remain four. W1's .025018 becomes .22516 with Holm over nine individual tails. The exact omission signs match the sampled Euler signs. The closest omission, E5, leaves 4,397 against a median of 4,398.

### Follow-up C results

At denominator 489, the largest totals clearing the .025 and .05 thresholds are 4,280 and 4,373 for Euler, 4,050 and 4,160 for N1. Holm therefore allows at most 4,160. For a panel score S, P(minimum ≥ s) = P(S ≥ s)^k for k independent draws. Differencing gives a mass function. Convolve it while tracking zero, one or two panel misses, and separately propagate the marginal total and breadth. A second index counts optimized panels, dividing by the number of subsets at the end. Power is conditional on the original empirical cutoffs.

|Choices per panel|Both tails|≥7 wins|Full rule|P(sum ≥ 4,829)|
|---:|---:|---:|---:|---:|
|1|.01239|.09328|.01143|.59692|
|2|.28173|.61002|.27146|.03138|
|4|.92698|.98560|.92321|.00000328|
|8|.999967|.999996|.999963|<10⁻¹²|
|16, 32, 64 each|>1−10⁻¹²|>1−10⁻¹²|>1−10⁻¹²|<10⁻¹²|

These are properties of the proposed generators. The last column measures the chance of a packet at least as deep as observed and supplies no additional lower-tail test. Per-panel integer scaling floors each mass to units of 2⁻⁶⁴. At most 1,500 masses are lost by less than one unit each at a panel. Each subsequent normalized product loses less than one unit per retained coefficient (under 5,000 per miss count). Mixing over subsets averages earlier errors. Even allowing four arrays for each of nine panels gives an absolute loss below 10⁻¹². Values near machine precision in power.json should be read as bounds. B's primary pooled Euler probability uses unrounded integer counts.

For m = 0 through 9 randomly located panels taking the best of 64, the full rule detects 1.14%, 3.95%, 11.01%, 24.51%, 44.04%, 66.36%, 86.91%, 99.87%, >99.99% and >99.99% respectively. Even a strong rule in a minority of panels can escape this screen. The 17 independent inverse-CDF simulations (100,000 packets per setting, arms dose and subset with case k or m) all passed the fixed check. The largest absolute difference across all four probabilities was .00256.

### Follow-up D results

|Suffix scoring null|Rejection mean|Lower p|Insertion mean|Lower p|
|---|---:|---:|---:|---:|
|N1, clock 0 fixed|9.811|.5455|9.830|.5450|
|Suffix histogram fixed|9.977|.4622|9.991|.4560|
|Also fix both endpoints|9.997|.4556|10.015|.4320|

Rejection took 176.79 s and insertion 147.09 s. The two methods agreed within 1.00 combined standard error for means and 1.94 for CDFs. The insertion law is uniform because deleting the last inserted type uniquely recovers the prior word, occupied gaps and run lengths. With b bad gaps out of n+1 and c copies added as t runs repairing r gaps, the number of placements is C(b,r) C(n+1−b,t−r) C(c−1,t−1). The next bad count is b−r+c−t. Weight by remaining completions and choose uniformly within a placement class. Exhaustive insertion recovered exactly 12, 38, 74, 720 and 864 internal words on the five fixtures and agreed across all join checks. Holding more of the observed suffix fixed never put the packet near the lower tail.

### Follow-ups E and G results

The direct path audit used 31,013 / 37,398 / 427,358 / 3,119 / >2 million / 97,565 / 380,642 / 71,186 / 113,464 simple paths in panel order. Path multiplicities include parallel choices. Each added vertex deletes one row and column of the remaining minor, updated by integer adjugate arithmetic. At every completed start the multiplicities summed to the corresponding full tree count.

E3's literal path audit is UNKNOWN at the cap. The separate grouped calculation checks W2 against the literal path sum and obtains E3's first moment numerator 42,117,227,766,056 over 60,414,309,936 trees, mean sum 697.13993. It uses at most 46,683 states per layer. Extending a group of c paths with total length s by k parallel choices of total length d produces ck paths of total length ks + cd. For each group, multiply by its complementary minor and attached component size, then add the fixed lengths. All reduced starting vertices accounted for every tree. The eight direct moment numerators and the grouped E3 numerator agreed exactly with the corresponding B histograms.

### Follow-up F results

Of 489 nonroots, 287 have only distance-decreasing outgoing choices. The observed trees use a decreasing exit at 388 signs in total. Assigning weight z to such exits and one elsewhere gives the generating polynomial as a cofactor. Using a base greater than the number of unconstrained assignments separates the integer coefficients without carries. The highest coefficient counts exactly the optimal trees in A. All 24 variable ternary cases and six tiny fixtures passed. Wilson sample means of preferred counts were within 2.47 standard errors of the exact means across the 27 panel-weight combinations.

|Weight|Expected preferred exits|P(count ≤ 388)|Simulated mean depth|Original rule calls / 9,999|
|---:|---:|---:|---:|---:|
|1|394.69|.1776|10.085|109|
|2|424.63|1.57 × 10⁻⁸|8.484|4,985|
|4|449.25|1.43 × 10⁻²³|7.185|9,738|

The directions matter. Uniform trees have an inclusive **upper** tail of .859 for excess preferred exits. The small lower tails apply to the deliberately biased mechanisms. They show that the Eyes have too few preferred exits for those strong local preferences under these fixed graph laws. The original rule catches roughly half the weight-2 cases.


## Limits

The calibrated miss covers the specified clock-24 suffixes, terminal roots, pooled mean and seven-panel requirement. The Euler law conditions on each pair table and both endpoints and draws panels independently. It can miss a rule that affected the table itself or linked the panels. N1 preserves the whole-body histogram and no doubles but can move the suffix boundary signs. Neither is a general model of encipherment. The conditional power checks quantify sensitivity on these graphs and banks only. The literal E3 path check was capped, but no primary trials or tree histograms are missing. No unknown-key search, owner gate or readable output.

## Next

No further depth screen recommended on these same panels without an independent prediction of which departures are constrained. The exact conditional distribution is already available, and additional uniform draws would not resolve the weak sensitivity to partial ordering.

WORK_SUMMARY id=W559 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
