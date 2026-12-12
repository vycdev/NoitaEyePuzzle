# W550 — Measure nesting of consecutive return arcs (Codex worker, GPT-6, 2026-12-12T13:44:47Z–2026-12-12T14:39:39Z UTC)

## Result

The Eyes have 317 nested and 303 crossing returns. The slight nesting excess disappears against sequences preserving directed neighbors (upper tail .525).
A partial exact count proves the directed upper tail is at least .07694, even if all uncounted arrangements score lower.
The prescribed test missed all 24 three-leaf stack plants. Shuffling across blocks creates long arcs that enclose more hub returns than the short stacks do.
Counting only ranks seen twice detected 24/24 of those plants, with 1/24 false calls. The Eyes showed no excess under that diagnostic either.
The original test remains UNCLEAR. Neither the negative comparison nor the better calibrated diagnostic rules out a stack convention or identifies a cipher.

## Test as fixed before running

Batch 26, W550 only. I2295-4 concerns gap suppression and I2301-4 order after matching marginals. Targeted searches of notes/IDEAS.md and data/research-map.json for return arcs, crossings, interleaving, nesting, ABBA/ABAB, LIFO and the IDs found 900-O03 (crossings among all pairs on synthetic encoder families), no identical test. W456 asks where short returns cross line boundaries. Known opening, atlas and gap facts inform this design. The untested prediction at registration is an excess of reverse closure among overlapping consecutive returns even after conditioning on directed edges.

* Use W536 load and physical replay with scripts/corpus.py, reconciling data/derived/{messages.json,trigrams.csv}. Drop raw index zero, rank ascending, clock 0 = 66. Natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Mask clocks [0,24) and union of both legs of 18 pairs in results/eye_passage_context_atlas_20261029/ATLAS.json. Never bridge a hole or boundary. On maximal free runs link each occurrence to the next of its rank. For distinct ranks count only four distinct endpoints i<j<k<l forming ABBA (B closes first, nested) or ABAB (A closes first, crossing). Use pooled S=(nested−crossing)/(nested+crossing). Recount by active arcs and by explicit endpoint quadruples.
* N uniformly permutes all free ranks within each body together, rejecting any doubles including joins. For dense hubs insert the most frequent symbol into distinct free gaps of shuffled others before rejection, which conditions exactly on no internal doubled hub. D uses W517's uniform directed Euler sampler per free run, both endpoints fixed, retaining identities and duplicates. 999 independent draws each. Record distinct free configurations by run and jointly, movement, leave-one-panel-out signs against corresponding null means and exact local D support by enumerating every run ≤10. Undefined local ratios reported separately. An empty pooled comparison gives UNCLEAR. One directional hypothesis requiring both contrasts. Apply Holm .05 over two inclusive plus-one upper tails and require both excesses positive. No selection by deletion. Calibrated miss NOTHING, pass SIGNAL, failed calibration or replay UNCLEAR.
* 24 independent positives and 24 independent negatives with same masks and fixed cells, each with 199 N and 199 D under same decision rule. In each run choose a random hub avoiding fixed neighbors, put floor((length−1)/12) full blocks with shared hub H a H b H c H c H b H a H and fresh distinct nonhubs without replacement across blocks in that run. For negatives uniformly permute the **whole run's** multiset of nonhub excursions before interleaving H (exact Euler control). Fill leftover cells with distinct unused ranks avoiding fixed neighbors, short runs without blocks similarly filled. Keep legal heads and no doubles. Require ≥18 positive calls and ≤2 false calls. Seed Python Random with SHA256(W550|arm|case) as big-endian integer. No cipher fit, reading or recovery gate.

### Follow-up A — How much freedom does D actually have?

Before counting support, calculate the number of distinct vertex strings per run by an exact directed matrix-tree determinant times local factorials divided by parallel edge factorials. Enumerate all runs with ≤500,000 strings by a second, degree-based trail recursion with connectivity pruning. Compare counts and local (nested,crossing) histograms to the primary D sample, verify each sampled string is legal, and give exact conditional tails by histogram convolution if the complete support is tractable. Report any remaining large supports explicitly. This audits the conditional comparison, with no new signal criterion.

### Follow-up B — Does the stipulated power control target the pooled statistic?

Fix before obtaining the calibration counts. A hub contributes two crossings per leaf and the positive only nests within triples, whereas the D shuffle mixes triples. Compute the exact D upper tail at the positive statistic by counting uniform perfect matchings of nonhub excursion positions, first for the prescribed positive and then for two diagnostics. Compare with a blockwise shuffle of the six excursions inside each triple and with one stack spanning every leaf in a run (all first visits then reverse order) against D. Validate the matching recurrence by exhaustive permutations for small sizes. No grading substitution. These comparisons separate scale of nesting from the power of the particular test.

Correction during the B unit test, before evaluating its tails. The first hand calculation missed H arcs fully inside leaf arcs. The exhaustive q≤4 check rejected it. For leaf-only n,c, each overlapping leaf pair adds exactly two enclosed hub intervals in total (count interior leaf positions), so full counts are (3n+2c,c+2q). Thus the positive has S=1/5, and the exact tail uses 6n+c≥6q summed across runs. Keep the primary sweep, quadruples and decision unchanged.

### Follow-up C — Test the closure order without the hub contribution

Fixed after B and the positive simulation, before the main Eye reference tails. Motivation is the exact control reversal. Diagnostic only, never replaces the all-arc decision. Restrict both arcs to ranks occurring exactly twice in their free run, except omit the rank equal to the immediately following masked cell if present (to free the terminal choice). Apply the same S, N and D with identical masking, counts, sweeps and quadruple replay and 24+24 new hub cases generated by the same law. Add a stricter test of order with the shape of the stack fixed. Freeze all ineligible positions, all opening ranks and the locations of all closes. Uniformly choose any live opener at a close, except an immediately preceding opening. The number of choices is fixed by the schedule, hence each legal assignment is equally probable. Total overlaps are also fixed. Convolve the exact distribution of the number of older live openers at each close. Check by direct enumeration for small schedules. Report all three one-sided tails, requiring three positive differences and Holm .05 over the three for a diagnostic call. Require ≥18/24 positives and ≤2/24 negatives at 199 N,D each plus exact role tail, and separately give results for N,D alone. No promotion on a follow-up. N may jointly place two frequent symbols by counting nonadjacent assignments before rejection, with identical law. Seed prefix C.

### Follow-up D — Remove Euler sampling error on the two large runs

Extend A by contracting single-use internal vertices into labelled edges and splitting at a fixed edge depth. For each feasible used-edge set enumerate prefixes and reversed suffixes separately. Count internal closes against live arcs on each half. Among arcs spanning the cut, equal order on the two half scans gives nesting, disagreement gives crossing. Combine counts, dividing labelled multiplicities by original parallel-edge factorials. Check small runs by A and both large run totals by exact determinants. Target the all-arc joint D histogram and exact upper tail with convolution. Use C++ only for this counting, with generated build files under generated/work_W550. If too costly within 40 minutes of computation, leave exact tails UNKNOWN and retain the original MC comparison. No optional selection or change to the decision.

### Follow-up E — Hold each individual return gap fixed

D preserves transitions but moves most gaps. As a sensitivity check of “even when individual gaps look ordinary,” pin the ordered gap vector for each rank in each run, including multiplicity. Fix every occurrence of either masked neighbor in that run to make joins safe. All other repeated-rank patterns may translate without collisions, with arbitrary remaining singleton assignments. Sample the uniform placement reference by a reversible random-scan kernel. Choose a repeated pattern uniformly and replace it by a uniform legal translation, including its current one. For each run take 40 updates per movable pattern in expectation to a common ancestor, then 999 independent equally long branches from that ancestor. By reversibility the observed and branch endpoints are exchangeable under the uniform conditional null even without mixing. Repeat independently at 4 updates per pattern as a movement check. Report acceptance, movement, counts and one-sided plus-one tails for both chain lengths with no selection. Verify detailed balance on small examples by enumeration and every gap vector on all draws. This additional conditional comparison is diagnostic only and cannot rescue failed calibration.

### Follow-up F — Power for a literal stack rule on the observed transition graphs

The hub positives are structurally unlike the Eyes. Use observed endpoints, directed multiplicities and masks for a stricter conditional power check. Generate 24 new positives and 24 negatives. At each step compute the number of distinct valid completions for every outgoing choice, discarding zeroes. Negatives choose in proportion to these counts, exactly uniform. Positives use the same probability of a fresh versus previously visited rank at that state, but if returning always choose the most recently seen legal rank. This is a local decision, without inspecting the eventual S. Count steps with ≥2 feasible return options and how often the observed path takes the latest versus the exact conditional expectation along it. Do not treat the latter as an independent test. Verify by direct enumeration of small graphs and check every generated directed table. Apply the original S and C diagnostic with fresh 199 N and D per case, same cutoffs. Report power, failures and signed margins without regrading the original comparison. Prefix F in the draw seeds.

### Follow-up G — Could an observer given the exact local rule do better?

F finds only two exposed choices on the actual paths. Measure information about that same strict rule versus uniform D, even for an observer given both laws. Multiply their exact conditional next-step probability ratios on the observed path and on 4,096 fresh independent D and 4,096 F samples (seeds G.D and G.F). An older choice with a newer feasible return makes the ratio zero. Validate likelihood normalization exhaustively on small cases. Give the descriptive D upper tail at the observed ratio with ties and a conservative power upper bound at size .05 for **any** test on these graphs. For L=dF/dD and a rejection function T, E_F T ≤ .05t + E_F[(1−t/L)₊] at every t>0. Estimate the latter from independent F samples using a simultaneous one-sided Hoeffding 95% bound for t=1,2,4,8,12,16, and take the minimum. This measures sensitivity conditional on the graphs, without a new Eye claim.

### Follow-up H — Independent check with exact averaging outside W3

W3 alone supplies 355/620 comparisons and its full enumeration is expensive. Independently enumerate W2 by plain DFS on labelled edges after contracting singletons, counting quadruple relations by direct arc endpoints, and require equality to the split histogram. Average D over every arrangement outside W3 exactly, then sample only W3 (32,768 independent trails, seed arm H.W3). Use the exact conditional tail contribution in [0,1] per draw with a two-sided 99% Hoeffding interval for the D tail. Report the exact tail with the observed W3 fixed and conditional mean after omitting W3. This checks robustness to the largest run regardless of whether D's optional complete enumeration finishes. No new decision.

### Follow-up I — Lower bound on achievable sensitivity to F

The G upper bound does not establish how much power is attainable. Fix L≥8 for a simple detector of the same conditional F alternative. This cutoff is exploratory, chosen after G, and above the observed ratio. Assess only on independent fresh simulations, 8,192 per law from I.D and I.F. Use exact one-sided binomial bounds with joint ≥99% coverage (lower F, upper D, .005 each). Claim sensitivity to this specific alternative if the upper D rate ≤.05 and the lower F rate ≥.70. Recheck path likelihoods on the first 24 samples per arm by prefix counts without relying on the suffix refresh used to sample. No new Eye scoring, selection or gate credit.

### Follow-up J — Resolve the scale of the planted-control reversal

On synthetic data only, vary the maximum stack size k through 1..24. In each run keep the same q leaf pairs, hub, filler and endpoints. From the left nest groups of k leaves (all first visits then reverse order), with any remainder as the last group. This leaves both null laws unchanged across k. Compute the exact joint D distribution of leaf nested and crossing counts by opening/closing recurrence. Check against B at k=3 and 24, and check normalization. Also use 24 fresh independent hub assignments with a uniformly shuffled negative per assignment, 199 shared N and D draws each (seeds J), and the original two-comparison rule. Report detection counts at all sizes and the first reaching 18/24, subject to ≤2/24 negative calls. The sweep is a power curve with no new Eye evaluation or retrofit of the primary control.

### Follow-up K — Exhaust short N supports too and audit the simulations

The requested directed short runs have no local D statistic. Also enumerate every equality pattern for N on each ≤10 run. Count all assignments to the body multiset with no doubles and both joins respected, including the number of legal completions on the other runs. Verify each total against a separate whole-panel recursion, and compare the N sample with the exact conditional empty mass and range. Independently recount the original 999 N and 999 D draws via two-rank projections. Check every sampled local histogram against its enumerated support when available, recover movement counts, pooled and deletion signs independently. No change to decision.

Correction during K. The first projection code assumed both middle blocks in an alternating sequence had to be singletons. Its equality check failed on the observed runs. For any four successive blocks take the last occurrence in each of the first two blocks and the first occurrence in each of the last two. This gives exactly one crossing, also for long blocks. Corrected before using this recount. No original counts or rule changed.

### Follow-up L — What can interior revisits change?

C drops multiply returning ranks. To separate their influence, split the primary counts into two doubletons, one doubleton and one rank seen more often, and two ranks seen more often (use actual multiplicity, no masked-neighbor exception for this decomposition). Compare contributions to pooled S against the existing D draws, no maximization. Then fix every rank's first and last position per run and assign all interior visits to interior slots, preserving each multiplicity, no doubles and both joins. Enumerate the legal assignments exactly and also restrict them to those preserving all directed neighbors. Report pooled conditional ranges, sizes and inclusive upper tails if nonempty, with no new signal criterion. This checks how much closure order the first/last schedule already forces.

### Follow-up M — Can a strict subset prove the D tail exceeds .05?

The full W3 run emits progress counts but no histogram until it finishes. Its first 2,000,000 of 19,944,726 cut sets covered 17,712,785,395 trails, with a projected overrun. Freeze a separate one-sided certificate using those 2,000,000 sets in increasing edge-mask order (or complete sets within 1,200 seconds, whichever comes first), emitting partial histograms. Do **not** condition the denominator on them. Combine qualifying paths only with H's complete other-panel distribution, divide by the full matrix-tree count, and count unvisited W3 paths as zero successes for the lower bound and all successes for the upper. If the lower bound exceeds .05 then a small exact D tail is impossible regardless of the remaining paths. Validate partial mass and score via small full runs and the same cut at a second depth on W2. A bound cannot supply an exact full tail. This does not extend D's full-census budget or regrade the mandatory screen.

### Follow-up N — Sensitivity to imperfect compliance

The fixed L≥8 detector calls only paths where every exposed return chose the latest feasible rank. On that support, if the rank is forced with probability λ and otherwise follows the uniform trail continuation, each such step has probability relative to F of λ+(1−λ)q, with q the uniform conditional probability of choosing the latest among feasible return ranks. Keep the fresh/return choice law unchanged. Use 16,384 fresh F samples, arms N.sensitivity.0 and N.sensitivity.1 with 8,192 each. Multiply the detection indicator by the product of those factors to estimate sensitivity for λ=0,.25,.5,.75,1. Bound all five by simultaneous two-sided Hoeffding intervals at 99%. Independently check the two endpoints against I's independent direct rates and check interior weights by exhaustive tiny path probabilities. No new Eye scoring, threshold choice or primary credit.

## What was run

From the repository root, use `python3 -B scripts/work/W550/<name>.py` (system Python 3.9.6, standard library), with `sh scripts/work/W550/build.sh` before native counts. The latter uses installed clang++ with C++17 and -O3. All paths below are stems under `scripts/work/W550/` and matching JSON receipts under `results/work/W550/`. Times are elapsed seconds per invocation and overlap. Two heavy processes maximum. No downloads or installations. The initial compiler wrapper reported a denied system cache write. Subsequent builds call the installed compiler directly with the SDK and repository-local temporary directory.

| Test | Script | Seconds | Work |
|---|---|---:|---|
| Primary | main | 411.36 | 1,998 Eye surrogates, 19,104 calibration surrogates |
| A, B | support, power | 0.56, 4.74 | exact sizes, 17 small histograms, exact hub tails |
| C | double | 71.76 | 48 new controls, 1,998 Eye surrogates, role convolution |
| D | census, halves.cpp, combine | 2,400 cap | optional complete enumeration |
| E | gaps | 36.99 | 2 × 999 branches |
| F | local | 97.88 | 48 controls × 398 surrogates |
| G, I | likelihood, detect | 88.12, 186.47 | 8,192 and 16,384 simulated packets |
| H | average, direct.cpp | 54.36 | exact outside W3, then 32,768 W3 draws |
| J | scale | 62.99 | exact matching law, 24 sizes on 24 common designs |
| K, L | audit, interior | 22.48, 8.36 | replay, short N margins, first/last positions |
| M | bound | 1,000.42 | partial enumeration with full denominator |
| N | sensitivity | 102.72, 102.41 | two batches of 8,192 plus aggregation |

Run primary and support before audit/average/bound, power before scale, main before interior. D uses census then combine only on completion. For sensitivity, run with argument 0 and then 1, followed by no argument to aggregate after detect. The generated binaries and two intermediate sums are disposable. All seeds are in the scripts. For instance `eye.0.D` uses cases 0…998, the plant arm is `pos` or `neg` with cases 0…23, C plants prefix the case with C. The same Wilson last-exit Euler sampler used through W517/W372/W214 is imported directly from `scripts/lag4_isomorph_precision.py`. Each labelled trail has equal probability and each vertex string has the same number of labellings. N uses rejection from uniform permutations. When a rank exceeds one fifth of free sites, count nonadjacent placement choices by suffix DP respecting holes, then uniformly shuffle others. Reject residual doubles including joins. Conditioning first on one or two frequent ranks saves work without weighting the survivors.

## Results

### Primary comparison

Reconstructed all 1,036 physical triangles (3,108 eyes), checked CSV, ranks and atlas forward maps. Removing the nine external frames leaves 1,027 positions. The mask leaves 448 positions in 19 stretches, 101 consecutive-return arcs, 620 overlapping pairs. W2 and W3 supply 513 of those pairs. The pooled S is **14/620 = .022581**. No scoring crossed a mask. No pooled comparison was empty.

| Reference | Mean S | SD | Eye minus mean | ≥ Eye / 999 | Upper p | Holm p |
|---|---:|---:|---:|---:|---:|---:|
| N | −.027875 | .082499 | +.050455 | 268 | .269 | .538 |
| D | +.025941 | .067776 | −.003361 | 524 | .525 | .538 |

Both references produced 999 distinct joint configurations, all changed from the observed one. N varied all 448 sites, D varied 317. The sweep counts older and younger live starts at each close. The independent enumeration pairs consecutive endpoints using strict inequalities. They agreed for all 401,869 primary run evaluations including controls. K's corrected two-rank projection also reproduced both entire Eye reference histograms, each deletion contrast and all distinct counts. On a two-rank projection a block of length r between opposite blocks contributes r−1 nests, and every four successive blocks give one crossing.

| Panel omitted | N difference | D difference |
|---|---:|---:|
| E1 | +.05965 | +.00037 |
| W1 | +.05193 | −.00338 |
| E2 | +.05206 | −.00394 |
| W2 | +.01319 | −.02859 |
| E3 | +.03633 | −.02364 |
| W3 | +.11863 | +.08226 |
| E4 | +.04850 | −.00514 |
| W4 | +.05042 | −.00336 |
| E5 | +.05204 | −.00338 |

These are signs of differences against the same draws after omitting a panel. E1's small positive D difference is sensitive to simulation error. W4 has no observed pair.

### Configuration counts and local ranges (A, K)

Only nine runs move under D. The last two columns count sampled strings and sampled strings other than the original. The other ten runs each have one possible D string, zero movement and zero overlapping pairs.

| Run | Nested / crossing | D possible | D seen | D changed |
|---|---:|---:|---:|---:|
| E1 [24,52) | 1 / 7 | 24 | 24 | 23 |
| W1 [86,102) | 0 / 1 | 2 | 2 | 1 |
| E2 [96,117) | 1 / 2 | 3 | 3 | 2 |
| W2 [24,101) | 89 / 69 | 1,387,968 | 999 | 999 |
| E3 [24,62) | 18 / 17 | 288 | 274 | 273 |
| E3 [90,136) | 29 / 21 | 570 | 478 | 478 |
| W3 [24,123) | 174 / 181 | 92,759,007,168 | 999 | 999 |
| E4 [24,56) | 5 / 4 | 8 | 8 | 7 |
| E5 [100,113) | 0 / 1 | 2 | 2 | 1 |

W1 and E5 move without changing their scores. On the 17 small supports, every sampled bin was legal. E3's second run visited 216 of 225 count bins, the others visited all. The D size is the number of directed spanning trees toward the terminal times the product of factorials of outgoing degrees (subtract one before taking the factorial at each nonterminal), divided by the product of parallel-edge factorials. Independent enumeration agrees on small runs. The joint support has 48,695,111,345,162,444,718,735,360 strings.

Every run of length ≤10 has exactly one D path and **undefined** local S, since both counts are zero. For N, exhaustive equality patterns weighted by legal completions of the rest of the same panel give the following bounds conditional on a nonempty score. The full-body counts agree with the separate recursion and ten tiny direct enumeration checks.

| Run | N feasible patterns | N probability empty | Nonempty N min…max |
|---|---:|---:|---|
| W1 [24,28) | 5 | .999746 | −1…−1 |
| W1 [56,59) | 2 | 1 | undefined |
| E2 [24,33) | 1,235 | .983015 | −1…1 |
| E2 [61,64) | 2 | 1 | undefined |
| W4 [24,33) | 260 | .982603 | −1…1 |
| W4 [66,67) | 1 | 1 | undefined |
| W4 [110,119) | 260 | .976592 | −1…1 |
| E5 [24,32) | 327 | .979495 | −1…1 |

### Why the primary calibration failed (B, C, J)

The primary rule detected **0/24 positives and 1/24 negatives**. All positives scored .2 (252 nests, 168 crossings) and had both p values 1. Across plants, N means were .41375–.43651 and D means .43805–.44752. All 28 three-leaf blocks together give 84 distinct leaf pairs counted across runs.

A leaf pair means the two visits to one nonhub. With q such pairs and n nested, c crossing relationships among leaves alone, the full counts are (3n+2c, 2q+c). Every leaf arc crosses two hub arcs. Each pair of overlapping leaf arcs accounts for two intermediate leaf positions in total, each enclosing another hub interval. Long arcs from interleaved blocks thus create many extra nests. Under D, all perfect matchings of leaf slots are equally likely. At height h each close can select any of the h live starts with j older starts, adding j nests and h−1−j crossings. Exhaustive permutations through q=4 agree.

* The exact D tail for S≥.2 is .9999999999875. Restricting permutations to each triple instead gives 15⁻²⁸ ≈ 1.17×10⁻³³. The block boundaries matter.
* One stack per run scores .813022 (1,629 / 168), exact D tail 5.82×10⁻⁷⁹. J's 148,240-bin joint law agrees with B. Sizes 1–5 detected 0/24 each, sizes 6–24 detected 24/24 each, with 0/24 shuffled calls. Size 5 has S=.4372 and D tail .56491, size 6 has S=.5314 and tail .00219. This transition applies to these run lengths and this generator.
* C's doubleton statistic scored 84 / 0 on the positive plants. Both the N,D rule and the three-way rule detected 24/24 positives with 1/24 false calls. All 329 legal five-pair assignments checked against the exact role law. On the Eyes, 139 / 152 gives S=−.044674, below N (−.030011, p=.559), D (−.032806, p=.556) and fixed opening/closing roles (−.024055, exact p=.593855).

### What survives stronger conditioning (E, L)

* Fixing ordered gaps gives means .016225 and .015954 with upper tails .435 and .417 at 40 and 4 updates per eligible pattern respectively. All proposals use a legal placement. 80.85% and 81.08% of updates changed one. Of 83 eligible patterns, 78.98 and 78.74 moved on average, with 999 distinct placement vectors at each depth. Detailed balance held on all three enumerated boards (8, 3 and 10 states). The two depths are checks of movement, not independent evidence about the Eyes.
* The 139 / 152 two-doubleton counts contribute −.02097 to pooled S. Mixed pairs (153 / 130) add .03710 and pairs of higher multiplicities (25 / 21) add .00645. Mean D contributions were −.01684, +.03273 and +.01006. Thus the small positive total depends on higher multiplicities, as it also does under D.
* Holding all first and last positions leaves 17 interior slots. W2 permits 26 assignments, W3 permits 27 and every other run only one. Direct and recursive enumeration agree. Of the 702 combinations, 289 meet or exceed the observed S (p=.41168), range −.016129…+.100000, mean .020200. Adding directed counts leaves only the original. This intersection cannot test the order further.

### A local last-in-first-out rule (F, G, I)

F makes the latest feasible choice only when returning, keeping the conditional probability of a return unchanged at each decision. Counts of legal completions agreed at 22,021 small prefixes. The only observed choices between two feasible returns were W2 clock 54→55 (25→62, weight 112 of 196) and W3 clock 26→27 (43→19, weight 7,181,968,896 of 14,292,474,624). Both took the latest. Summing the conditional probabilities along this particular path gives 1.074 expected latest choices, without treating these as independent trials.

| New transition-matched controls | Latest / exposed | Mean S | Mean difference from N / D | Primary calls | C calls |
|---|---:|---:|---:|---:|---:|
| F | 95 / 95 | .06554 | +.08961 / +.03878 | 3/24 | 0/24 |
| Uniform D | 51 / 104 | .01315 | +.04027 / −.01435 | 1/24 | 0/24 |

For this particular alternative a more informative quantity is the ratio L of path probabilities. A non-latest eligible return gives zero. Otherwise multiply, at each return, total feasible returning weight divided by the chosen weight. The Eyes give L=14,474,439/4,156,232 ≈ 3.483. With 247/4,096 D draws at least this large, descriptive plus-one p=.06053. The likelihood was checked against full prefix tables on 1,009 short trails. G's simultaneous power bound at size .05 was .92325 (minimum at t=4). The inequality follows by splitting L into a part at most t and the positive remainder, then changing measure to F.

Fresh I calibration of L≥8 gave 6,462/8,192 F detections (.78882) and 266/8,192 D calls (.03247). Simultaneous one-sided 99% limits give power ≥.77697 and size ≤.03786. All 48 prefix likelihood replays agreed. This establishes sensitivity when given these transition graphs and this exact rule. The observed ratio is below the cutoff, which was chosen after seeing it. No independent Eye evidence follows from the synthetic validation.

### Exact and sampled verification (D, H, M)

H independently checked all 7,067 W2 count bins by direct enumeration versus splitting. Including all other runs except W3 gives 524,963,697,131,520 possible configurations. On omitting W3 the observed S=.079245 versus exact mean .000653. Holding the observed W3 fixed instead gives pooled upper tail 108,869,156,802,048 / 524,963,697,131,520 = .207384.

Averaging exactly over those configurations at each of 32,768 independent W3 draws (all distinct) estimates the full D tail at .519740 with a 99% Hoeffding interval [.510749, .528732]. This interval covers simulation error conditional on the specified null. It says nothing about alternative mechanisms. The exact and partially averaged counts use integer cross-products for the threshold.

**A deterministic check of the negative comparison.** W3 has no parallel directed edges, including after contraction. Each trail belongs to just one set of edges used for its first 28 steps after contraction. For a fixed set, every prefix ends at the same vertex by flow balance and any reverse suffix with that complement can be paired with it. An overlapping pair within a half, or with just one spanning arc, is counted by the half containing a close in that scan direction. A pair of spanning arcs is counted once by the relative orders of their two openers, one scan from each end. Each unordered pair has a single comparison bit. XOR gives the crossings.

M counted 17,712,785,395 W3 trails (48,910 count bins) in 2,000,000 disjoint sets, matching the corresponding full-run progress total. Combining with all other panels gives **3,746,732,752,957,841,860,239,488** qualifying joint configurations already. Against the full denominator, the D upper tail lies between **.07694268 and .88598781** (rounded outward). No representativeness of the subset is needed. A tail below .05 is impossible. W2 gave the same histogram at cut depths 20 and 22 and by the direct method. The auxiliary `check.py` (3.24 s, clean rebuild 2.85 s) verified 143 split histograms on 99 finite graphs, including 18 spanning arcs, and all three counting methods on 512 words without doubles over up to three symbols through length ten, up to renaming.

D reached its 40-minute cap. The last progress line covered 6,000,000 of 19,944,726 sets and 39,805,166,111 trails at 2,360.02 s. That progress alone supplies no histogram. The exact pooled tail stays UNKNOWN. The OS denied a separate watchdog’s termination request, so I interrupted the owned command session directly at the cap and verified it ended. The reproduction script now enforces the same timeout inside the parent. The initial sizing probe had reached its subset-memory guard at depth beyond 25. For the production cut, depth 28 instead of the midpoint 31 and a larger subset allowance permitted the split. No score or null changed.

### Imperfect compliance (N)

For forcing probabilities 0, .25, .50, .75, 1, the L≥8 detector called an estimated **3.33%, 8.94%, 20.30%, 41.49%, 78.83%** respectively. The simultaneous 99% half-width is 1.46 percentage points rounded up. Both endpoints differ from I's independent direct rates by under .081 percentage points. The weight identity passed 140 finite path and parameter checks. The high power at strict compliance does not extend to intermittent use.

## Limits

The primary calibration failure requires UNCLEAR even though neither Eye tail is small. Only the original two contrasts enter the decision. Follow-ups are sensitivity studies with no further opportunities to declare a signal. Pooling weights long runs heavily. The overlap count is dependent within runs, the masks discard entire portions of the panels, and local edge constraints can remove nearly all choice. These controls test particular ordering laws. They give no family exclusion, no fitted key, no plaintext and no gate credit. Further draws on these same graphs cannot change the failed calibration or the proven lower bound, so the screen stops here.

## Next

Test whether the local-rule detector transfers to independently generated sparse transition graphs of the same lengths and label multiplicities (estimated 10–20 CPU minutes for 8,192 positives and negatives). This requires specifying a graph prior. The present conditional test gives no reason for a decoding run.

WORK_SUMMARY id=W550 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=55
