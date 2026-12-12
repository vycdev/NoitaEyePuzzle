# W576 — Calibrate reverse closure on sparse transition graphs (Codex worker, GPT-6, 2026-12-12T22:59:34Z–2026-12-12T23:41:14Z UTC)

## Result

The Eyes have 139 nested and 152 crossing pairs of eligible repeated labels. Random trails with the same directed transitions scored at least as high 56.20% of the time by exact count.
Both calibrations passed. The test detected 23 of 24 packets selected from 64 alternatives and all 24 hub stacks, with two and one false calls respectively.
A local rule that always took the most recent feasible close was much harder to detect. It passed the exact test in only 71 of 1,024 simulations on the Eye graph.
Only one of 71 eligible Eye closes had two feasible closing choices. The screen found no excess of reverse closure and leaves local stack conventions open.

## Test as fixed before running

Registered before computation. Batch 28, one upper-tail hypothesis. W550 Follow-up C already tested the twice-only statistic on E (published 139 nested and 152 crossing, D tail .556) and its hub plants. I2295-4 concerns gap suppression. Targeted searches of notes/IDEAS.md and data/research-map.json for the ID, reverse closure, twice-only, nested/crossing, doubleton, return arcs and ABBA/ABAB found no sparse calibration. The new comparison tests power across N-derived graphs. E is a replication on exposed data.

* Reuse W550 load, W536 physical and CSV checks against scripts/corpus.py and data/derived/{messages.json,trigrams.csv}. E1,W1,E2,W2,E3,W3,E4,W4,E5, drop raw 0, ascending ranks, body clock 0 rank 66. Mask [0,24) and both legs of all 18 results/eye_passage_context_atlas_20261029/ATLAS.json pairs. Never bridge maximal free runs. Within each run take ranks occurring exactly twice except the immediately following masked rank if present. Count alternating ABAB as crossing C and ABBA as nested R, ignore disjoint pairs. Pool before taking S=(R−C)/(R+C). Use integer comparisons. Empty pooled score, verification error or failed calibration gives UNCLEAR.
* D independently samples uniform directed Euler strings per run with endpoints, directed multiplicities and joins fixed, retaining ties and duplicates. Verify by enumerating labelled local exit orders versus all distinct vertex trails on short multigraphs, including circuits and parallel edges. Tabulate exact string support by W550 matrix tree count, empirical score support and inclusive tail at sampled maximum, exact attainable tails where feasible.
* Python Random seeded by big-endian SHA256(W576|arm|replicate), separate streams. For each i=0..23 draw one W550 N (uniform within-body free shuffle conditional on no doubles even at joins), take earliest highest S of 64 independent D packets as positive and one independent D as negative. Separately replay W550 C hubs with original W550 pos/neg seeds C0…C23 (triples of reversed excursions versus shuffled excursions). Each positive and negative gets 199 fresh D packets. The 64-way selection defines the alternative, never applied to the single test packet under D. Call for inclusive plus-one p≤.05 and positive excess over reference mean. Require ≥18/24 positives and ≤2/24 negatives **in each family**.
* After calibration check E by interval sweep, explicit eligible endpoint quadruples and W550 C. Use 999 fresh D, same rule. A calibrated hit gives SIGNAL, a calibrated miss NOTHING. Report E descriptively even on calibration failure. No decryption, fit or owner gate. Follow-ups are diagnostic only.

### Follow-up A — Exact D support and tails

Fix before exact score census. Enumerate local (R,C) distributions, keeping original parallel-edge divisors even after contracting internal singletons. Validate against direct enumeration on small graphs and matrix-tree totals on all completed runs. Try a meet-in-the-middle count on W3, with a 65 CPU-minute allowance for the full enumeration across at most two processes. On incomplete coverage bound the tail from counted mass and report the gap. Combine independent run histograms by integer convolution. Give S range, extremal mass, inclusive tail, ties and the largest attainable rejection probability at .05 using full D. For hubs use exact perfect matching counts. No change to decision.

Implementation detail for A, before the production W3 count. Two self-loops in the contracted W3 graph visit ranks of multiplicity four. Each can be removed with no change in eligibility or any eligible endpoint order. Restore it at any of the three remaining visits, independently, for a constant factor nine. Test against the full matrix-tree count. Finite tests include different cuts and the original parallel-edge cases. The preliminary unreduced timing sample is excluded from production.

### Follow-up B — Can ties make the sparse comparison powerless?

Fix before supplementary counts. For each of the 24 N seeds count exact (R,C) distributions for every run except W3, verifying totals by the tree formula. On fixing W3, a positive-denominator score decreases with C and increases with R (weakly at the endpoints). Bound the largest atom by summing the largest bin at each fixed R and separately at each fixed C, handling S=±1 and any empty case separately. Bound the smallest attainable inclusive upper tail more tightly by the mass of exposed faces of the (R,C) support of all runs outside W3. An extremizing pooled score maximizes the same linear functional on each component. Also derive the tie-free detection ceiling for best of k with 199 references, k=1,2,4,8,16,32,64. These are calibration diagnostics, no extra E decisions.

For B also tighten the interior atom bound by the largest mass on a strictly increasing sequence of (R,C) bins, since each non-axis ray through a translated origin has this property. Calculate exact hub tails conditional on a nonempty pooled score, retaining and reporting empty probability separately. For A check that the full E histogram implies the same tail as sorting the smaller support and querying its cumulative weights at each W3 bin.

For the p-value component of B, additionally lower-bound detection by rounding the 190th ascending reference quantile up by at most the graph-specific atom bound, clipped at one. Use the Beta(190,10) integral for its kth moment. This bounds rank detection alone, before the mean check.

### Follow-up C — Does best-of-64 sensitivity transfer to a local stack?

Fix before testing this alternative. W550 F chose among all previously visited ranks. Here restrict the choice to the diagnostic's eligible doubletons, on each of the 24 fixed N graphs and the E graph. Draw a uniform D step. If it would close an eligible label and at least two such closes have legal completions, always take the most recently opened feasible one and refresh the suffix uniformly if changed. This preserves the probability of taking an eligible close given the prefix. The choice is local, with no best-of-k optimization. Use 1,024 independent coupled D and forced packets per graph and the already fixed negative reference bank on each graph (999 E, 199 sparse). Report conditional S detection and mean shifts, exposures and likelihood ratios. The fixed-bank rates are descriptive. No additional E p-value or decision. Compare with exact E S cutoff when available.

At a contested close the likelihood ratio L of forced to D paths multiplies by total feasible close weight divided by selected weight, or vanishes for an older close. Compute completion weights by W550 determinants, check against exhaustive short prefix tables, audit refreshed paths, and replay the E path for feasibility. Since L is zero or ≥1, total variation is exactly D probability of any older choice. For any level .05 test on a specified graph, bound power by .05t + forced expectation of max(0,1−t/L) for t=1,2,4,8,16. Also bound by .05 plus total variation. Use simultaneous 99% one-sided Hoeffding margins over 25 graphs × 6 bounds. This checks how much the graph intrinsically limits detection. The graph laws and this diagnostic do not transfer to unrelated stack models.

### Follow-up D — Hold the opportunity to overlap fixed

Fixed before the conditional calculations. The same directed graph can change both which pairs overlap and their closure order. Use the exact A histogram first conditional on the observed total R+C, then on its separate value per run. Next, in each run delete ineligible ranks and write + for each first visit and − for each second visit. Condition D on this entire sign sequence, also checking a stricter version fixing the physical positions of the signs (the remaining positions are unlabelled gaps). A close with h live ranks contributes exactly h−1 overlaps, so the sign sequence fixes the denominator. This supplements W550 C's role law, which fixed opener names but did not retain the edges.

Use the unselected 24 original N seeds as conditioning examples and E. Count the complete (R,C) distribution and compare inclusion of the given trail, exact string support, maximum mass, upper tail and maximum attainable ≤.05 rejection size. Check the exact best-of-64 detection probability against an exact .05 upper-tail test (1 minus the 64th power of non-rejection mass). Verify by direct enumeration on small graphs. Set a 60 CPU-second per run and shape cap, and 25 CPU-minute total for shape counts. Any unfinished conditioning sets are UNKNOWN. No new signal or alternative pass route.

### Follow-up E — How much power is lost when the stack depth is given?

D's E sign-sequence maximum 29/291 is below A's 21/185 critical score. Fix this audit before further draws. Independently enumerate the E shape-constrained strings backwards, using incoming edges, check the forward role word and explicit quadruples. Give the exact unconditional D tail at the best shape-preserving reordering, and a binomial upper bound on the chance of passing the 999-reference rule at that optimum. Also check how much support remains if the order of opener identities is fixed.

To check transfer beyond the observed shape, take 1,024 independent uniform D packets on the E graph as shape seeds. Within each run keep the signs in order but allow gaps to move. Examine three ways of choosing between feasible completions. (1) Uniform over the shape class. (2) Project away ineligible visits, draw the next opener with probability proportional to the number of trails extending the eligible prefix, and at every close choose the latest feasible live opener. This has more freedom than C, which must keep the actual prefix. (3) Maximize S over the whole shape class, an oracle bound. Use the same exact unconditional D cutoff from A, and compare the exact conditional .05 cutoff with that shape supplied. Average within shape where possible and give simultaneous 99% Hoeffding bounds for the six rates over independent shape draws. Validate projected probabilities by exact counting on the observed shape. No new E decision or claim of held-out testing. Cap at 1,800 CPU seconds total for this sensitivity study. Count unfinished cases as [0,1] in power bounds. Use two or fewer processes.

### Follow-up F — Reference-bank uncertainty at the calibration boundary

Fixed before fresh draws. Two sparse false calls are exactly the allowed limit. Hold the 96 original calibration packets fixed and assess the probability of passing with fresh independent 199-reference banks. The hub distribution is exact. For each of the 24 sparse W3 graphs use 131,072 independent uniform accepted trails from a separate method. Shuffle each vertex's outgoing edge IDs, follow from the start, reject early termination. Validate acceptance against the exact last-exit fraction, count by interval endpoints, check sampled trails, and include the E W3 graph as an independent comparison to A. Average the other runs exactly via B. SHA256(W576|orders|i) as eight big-endian 32-bit words for C++ seed_seq and mt19937_64, E i=24.

For each selected score s, estimate the inclusive D tail at s and at s−9(1−s)/m for m=75,100,125,150. Use simultaneous 99% two-sided Bernoulli KL inversion for these bounded averages (48×5 sparse tails). The rank condition needs ≤9 references ≥s. With at least m references strictly below the shifted threshold as well, the mean is strictly smaller than s. Thus bound the full call probability above by the binomial rank probability and below by subtracting the best bound on failing the latter sufficient condition. Combine independent calls by Poisson-binomial recursion. Hub empty samples count as failure of a bank, at most 48×199 times the exact empty probability across calibration. These bounds describe changing only the reference seed, never a regrade.

### Follow-up G — Transfer the depth constraint to sparse graphs

E's upper bound for fixed signs is materially below the best-of-64 calibration rate. Fix the transfer before further draws. On each of the 24 sparse graphs draw 64 independent sign sequences under D (1,536 packets), with a fresh independent 199-reference D bank for every packet. Compare uniform, projected latest and optimal as in E, plus unrestricted best-of-64 as a benchmark, under the **original** plus-one and mean conditions. Integrate the first three within each sign class. Compare with the exact sign-conditional .05 test on the first three. For unrestricted positives use 64 new full D scores, independent of the sign draw. Use direct W3 draws and exact smaller-run histogram sampling where only scores are needed. Report simultaneous 99% two-sided bounds across these seven graph-average rates, conditional on the 24 graphs, treating each independent shape and reference bank as one bounded observation. No new E call. Budget 2,100 CPU seconds total with any missing observations bounded as [0,1]. For speed contract singleton interiors when projecting, keeping endpoints and restoring the constant labelled-edge multiplicity in checks. Reconcile constrained E sign counts before transfer.

### Follow-up H — Independent implementation audit

Before final verification, test the actual Wilson sampler's mapping from last exits and residual orders to strings on all 513 short graphs. For these graphs the non-root set has at most two vertices. Sum the geometric series of erased two-cycles analytically and check the exact probability of each successful labelled order, including repeated edges. Exercise the split signature at widths through 23 by feeding one designated partition of constructed trails, comparing to quadruple counts. Recompute all reported calibration decisions with exact rational means and check the original W550 D replay stream. No new E contrast.

### Follow-up I — How much selection alone buys on the actual graph

B's graph-independent bound is wide. Before integrating the rank probabilities, fix an E-graph calculation with 199 and 999 independently drawn references. Use the complete D score law to compute rank power and bound mean-check losses as in F for all k=1…64. Find the smallest k certified to exceed 75% detection and compare it with the tie-free ceiling. Also give the best-of-k rates for a direct exact .05 D test. The selections here are synthetic, with no reinterpretation of the observed E score.

### Follow-up J — What can a local choice explain?

Before a final mechanism audit, extend C to any rule allowed to redistribute the D probability of eligible closing moves among those moves at each prefix, keeping all other step probabilities unchanged. Bound its likelihood on the given E path. Independently count the possible E alternatives at each observed close by backwards reachability and full, uncontracted tree determinants. Check C on the hub graph by deriving the empty and perfect nesting probabilities and comparing to exhaustive short-hub path probabilities. No fitted policy, extra E statistic or threshold.

## What was run

Run `sh scripts/work/W576/reproduce.sh` from the repository root. Python 3.9.6 with `-B`, standard library, C++17 with Apple clang 21.0.0 on arm64 at `-O3`. The driver lists the exact arguments and runs serially. In this execution the two W3 shards ran concurrently, as did some independent follow-ups. The 65 CPU-minute W3 allowance includes the unreduced timing probe (61.4 CPU seconds, no credit), both partitions and the final reduced count. Times below are elapsed seconds unless marked CPU. All script names in this section are relative to `scripts/work/W576/`.

| Step | Scripts | Work and measured time |
|---|---|---|
| Primary | screen576.py | 24×65 sparse candidates and controls, 48 original hub cases, 96×199 D references, 999 E references. Calibration 71.57 s, total 76.45 s |
| A | census576.py, count.cpp, distribution.py | 466 short checks in 7.60 s, W2 at cuts 22 and 19, W3 cut 30 in two shards of 276.15 and 276.04 s (488.47 CPU s together). Exact combination 8.91 s, hubs 12.32 s |
| B | sparse.py | 24 exact distributions outside W3 and atom bounds in 34.57 s |
| C | local576.py | 25×1,024 coupled pairs in 249.07 s |
| D | shape.py, shape.cpp | 25 graphs × two sign constraints and E count constraints in 36.01 s |
| E | reverse.py, transfer.py | Backward replay 4.69 s, 1,024 shape classes sampled with replacement in 230.04 s |
| F | rejection.py, orders.cpp, uncertainty.py | 25×131,072 accepted W3 trails in 131.88 s, reference bounds in 50.31 s |
| G | graphtransfer.py | 1,536 packets, 305,664 fresh references and 98,304 unrestricted candidates in 1,180.54 s (1,039.61 CPU s) |
| H, I | audit.py, selection.py | Short sampler and high-width join replay 8.18 s, selection integral 53.47 s |
| J | policy.py | 71 eligible E closures, four finite hub sizes, 2.52 s |

The primary arms are `N`, `pos`, `neg`, `sparsepos`, `sparseneg`, `hubpos`, `hubneg`, and `eye` (replicate zero). Draw runs in panel/clock order. Reinitializing N by case gives the **same** graph for each positive and negative. Keep all W550 hub seeds and its original C replay stream separate. The frozen inputs, W536 checks, W550 helper code and `scripts/lag4_isomorph_precision.py` were read only. The compact receipts in `results/work/W576/` contain the primary counts, controls, exact component histograms and follow-up checks. `verify.py` checks the summaries and records hashes for the 25 temporary order histograms in `generated/work_W576/`. Rebuild them with `sh scripts/work/W576/build.sh orders` and `python3 -B scripts/work/W576/rejection.py`. The temporary files were removed after verification. Timing fields vary and C++ shuffle streams can depend on the standard library. The manifest also hashes the counts alone.

## Results

### One primary comparison

All three scoring routes agreed on E and every one of its 999 references. The masks leave 448 clocks across 19 runs. For each close the sweep counts still-live older openings as nests, younger openings as crossings. The quadruple replay independently forms the two endpoints of every eligible label and examines every pair. W550 C, both recounts and the physical reconstruction agree.

| Input | Calls | S range | Plus-one p range | Distinct reference scores per bank |
|---|---:|---:|---:|---:|
| N graphs, largest of 64 | 23/24 | .09635 to .30303 | .005 to .065 | 182–195 |
| Same graphs, uniform | 2/24 | −.22293 to .11465 | .035 to 1 | 183–195 |
| W550 C reversed triples | 24/24 | 1 | .005 | 187–198 |
| W550 C shuffled excursions | 1/24 | −.10204 to .21159 | .010 to .875 | 189–198 |
| E | 0/1 | −13/291 | .584 | 867 |

Each bank contained all distinct strings. All sampled reference maxima occurred once. A score equal to such a maximum gets .010 in calibration and .002 on E, one above gets .005 and .001 respectively. The one sparse miss was case 22 (zero-based). Cases 9 and 17 were the two sparse false calls at .050 and .035. The predeclared single comparison needs no Holm reduction. Selection from 64 defines the planted bias.

On E the mean was −.027930 versus observed −.044674. There were 583 of 999 draws at least as high and zero ties. Replaying W550 C's own 999 draws yielded its published −.032806 and .556. No text was generated or scored.

### Follow-up A and H — Full conditional law and verification

| Movable run | R | C | Legal D strings | Seen in 999 |
|---|---:|---:|---:|---:|
| E1 [24,52) | 1 | 1 | 24 | 24 |
| W1 [86,102) | 0 | 1 | 2 | 2 |
| E2 [96,117) | 1 | 2 | 3 | 3 |
| W2 [24,101) | 35 | 29 | 1,387,968 | 999 |
| E3 [24,62) | 7 | 7 | 288 | 283 |
| E3 [90,136) | 21 | 14 | 570 | 462 |
| W3 [24,123) | 69 | 93 | 92,759,007,168 | 999 |
| E4 [24,56) | 5 | 4 | 8 | 8 |
| E5 [100,113) | 0 | 1 | 2 | 2 |

The ten fixed runs contribute no pairs. Exact D has **27,364,552,020,963,435,638,716,416 / 48,695,111,345,162,444,718,735,360 = .561956863** in the upper tail, including 22,009,829,482,049,984,946,432 ties. Mean −.031809, SD .089496. There are 46,606 count bins, 33,780 scores, 149–437 overlaps, and no empty packet. S ranges from −217/289 to 23/45. The maximum occurs 110,592 times (tail 2.2711×10⁻²¹). The lowest attainable critical score at .05 is 21/185, size .0499366. W3 alone has tail .75870. All other runs together have 70 nests and 59 crossings, tail .23213. Neither component provides a separate decision.

**Why uniform.** Give each directed edge occurrence its own ID. The last exit at each nonterminal must point along a tree toward the end. Conversely such a tree with any residual exit orders forces the walk to use all edges. Wilson's directed loop-erased walks sample a tree with weight proportional to the product of reciprocal outdegrees over nonterminals, constant here. Shuffle remaining exits independently, including all terminal exits. Each vertex string has exactly the product of parallel-edge factorials many labellings. The directed tree determinant times residual factorials divided by this product reproduces each support.

All 1,533 no-double words through length nine on three labels gave 513 graphs, 450 with parallel edges and 177 circuits. Enumerating 29,115 labelled orders gave 21,423 complete walks. All corresponding last-exit orders drove the actual sampler back to their expected words. With two nonterminals a,b the erased a→b→a excursions sum to a factor 1/(1−Pab Pba). After this sum the tree probability is that factor divided by both outdegrees, whether the first walk reached the root directly or via b. There were 228 graphs with a nonzero cycle probability. All exact string masses were uniform. Exact rational recomputation agreed with all 97 primary decisions.

**How the large count fits.** Adapt W550's edge split to the eligible ranks. Group trails by their set of prefix edges, which fixes the cut vertex by flow balance. Assign edge sources to the prefix and all remaining positions to the suffix, scanning the latter backwards. Two arcs spanning the cut cross iff their orders in these scans disagree. XOR of packed pair-order bits counts these disagreements. Every other overlap is counted in the scan containing an entire arc at its close. Count all pairs of compatible halves. W3 had 7,529,543 disjoint groups after the factor-nine reduction, 17,199 final bins. W2 gave the same 2,178 bins at both cuts. Tiny histograms agreed on 158 graphs across 466 cuts. Another 132 designated joins, widths 2–23, agreed with quadruples. Integer polynomial convolution and a separate cumulative sum using 152R≥139C gave the same tail numerator.

### Follow-up B and I — Ties and selection strength

The 24 sparse supports span 2.0493×10²⁰ to 4.2361×10²⁵ packets. Even outside W3 there are always at least 51 overlaps and both counts are positive. A fixed interior score lies along a strictly increasing sequence in the remaining (R,C) plane after fixing W3. Dynamic programming in successive rectangles bounds its mass by .037184 on every graph. For the upper endpoint S*, each component must maximize (1−S*)R−(1+S*)C. Summing masses on each exposed edge or vertex of the smaller runs' joint support gives an upper bound **1.693×10⁻⁷** on the minimum attainable full tail on every sparse graph. Thus extreme scores are possible. The precise sparse maxima remain unenumerated.

Hub D has 6.0341×10¹³⁷ strings. Ignoring the names of leaf pairs gives a uniform perfect matching per run. At a close with h live pairs and j older than the chosen opener, add j nests and h−1−j crossings. W550's matching recurrence, transformed back to leaf counts, gives 148,240 bins including the one empty matching pattern across runs (probability about 5.82×10⁻⁷⁹). Among nonempty patterns the reversed triples have 84 nests and no crossings. The exact S=1 tail is 9.2373×10⁻⁴⁴. The no-crossing total including the empty-overlap case agrees with the product of the Catalan numbers. The hub critical score is 16/103 with size .0499734.

The bias from selection is substantial even without a stack. With B=199, passing the rank condition requires beating the tenth-highest reference. For k independent candidates and continuous scores, failure means all top ten are references. Thus detection is bounded above by 1−choose(199,10)/choose(199+k,10). Rounding the reference quantile up by the worst-case atom gives a conservative rank lower bound from B of .4648 for k=64. On the actual graph I gives a much narrower interval.

| k | Tie-free ceiling, 199 | E graph, 199 references | E graph, 999 references | E graph, exact D |
|---:|---:|---:|---:|---:|
| 1 | .05000 | .04992–.04994 | .04993 | .04994 |
| 8 | .33180 | .33138–.33144 | .33521 | .33623 |
| 16 | .54647 | .54596–.54600 | .55659 | .55940 |
| 32 | .78203 | .78159–.78161 | .80082 | .80587 |
| 64 | .94187 | .94166–.94167 | .95828 | .96232 |

The selected score s has mass F(s)^k−F(s−)^k for D cumulative distribution F. Multiply by the binomial probability of at most 9 or 49 reference ties/exceedances. For a lower bound subtract the risk of missing the sufficient mean condition in F, using a binomial Chernoff bound. The 999-reference bounds coincide to the displayed precision. Detection probability first exceeds .75 at k=29 for 199 references and k=28 for 999 or exact D. This is a population probability for these artificial alternatives, distinct from meeting a finite 18-of-24 rule.

### Follow-up C — A mechanism can be present and still be missed

On 24,576 sparse packets the uniform and strictly local arms passed the original fixed negative banks **1,230 (5.00%) and 1,806 (7.35%)** times. Mean S rose from −.02264 to −.00310. There were 39,365 contested closes on the original uniform paths, 19,734 already latest. The intervention increased S in 9,767 pairs but decreased it in 3,913. Changing an early close can change all later opportunities.

On 1,024 E-graph pairs the primary bank called 42 uniform and 65 local. Exact D called 45 and 71. The observed E packet has only one actual choice between two feasible eligible closes. At W3 clock 26→27, after 43, it took 19 (7,181,968,896 completions), the more recent opener, over 18 (7,110,505,728). This gives L=2,067,777/1,039,058, about 1.99. At W2 clock 54→55 the two W550 F options were 8 and 62. Only 8 qualifies here because 62 occurs four times.

On 5,869 short paths with 611 contested events, direct prefix counts reproduced the likelihoods and each forced distribution summed to one. For a rejection region A of D mass at most .05, splitting its likelihood at t yields the C bound since its contribution below the truncation is at most .05t. With simultaneous one-sided margin .06853, even an optimal level-.05 detector for this precise forced law has estimated 99% upper bounds of .609 on the E graph and at most .592 across these 24 sparse graphs. These bounds condition on the graphs, and concern one packet per decision.

### Follow-up D and E — Separating order from opportunity

| Constraints beyond D | E strings | Distinct S | E upper tail | Highest S | Size at .05 |
|---|---:|---:|---:|---:|---:|
| None | 4.870×10²⁵ | 33,780 | .56196 | 23/45 | .04994 |
| 291 overlaps | 7.277×10²³ | 182 | .57175 | 145/291 | .04260 |
| Overlap total per run | 2.312×10¹⁹ | 161 | .64695 | 139/291 | .04898 |
| Opening/closing signs per run | 47,278,080 | 45 | .42105 | 29/291 | .04678 |
| Signs plus opener order | 10,368 | 2 | .33333 | −13/291 | 0 |
| Signs plus their positions | 2 | 1 | 1 | −13/291 | 0 |

The last two rows impose separate restrictions. The two position-fixed strings differ in E3 [24,62). On the 24 unselected N seeds, fixing the sign sequence alone leaves 30–128 scores with exact .05 rejection sizes .02659–.04973. Exact best-of-64 powers range .82177–.96180. Fixing positions leaves only 1–32 strings and one or two scores, with no possible rejection on any graph. Shape enumeration agreed on 160 checks over 3,874 finite trails and with backward replay on E.

Even choosing the best possible E closing order **and** opener order with signs preserved gives just 160 nests and 131 crossings. Under ordinary D its exact upper tail is .069351. The probability of passing with 999 fresh references is at most .005104 by the binomial count alone. With signs supplied to the null too, this optimum has tail .000585. Changing what is held fixed changes the target question.

### Follow-up F — Would fresh reference banks change calibration?

The independent rejection method accepted 3,276,800 of 57,661,504 W3 orders. Per graph acceptance ranged 2.06–20.51%, with trial counts within 2.31 negative-binomial standard deviations of the exact expectation. All 7,394 sampled E W3 count bins occurred in the census. Integrating other runs exactly yielded a pooled E tail estimate .562199, versus exact .561957.

Holding the 96 calibration inputs fixed, the simultaneous 99% interval for passing with entirely new reference banks is **[.8498,.9390]**, rounded outward. Sparse positives alone pass with probability at least .99988. The main uncertainty comes from sparse negatives 2, 9 and 17, with estimated true inclusive tails .0542, .0543 and .0381. The empty-bank correction across hubs is below 5.57×10⁻⁷⁵. This quantifies repeatability of the reference draws conditional on these plants.

### Follow-up E and G — Power with the opening and closing sequence held fixed

The simulated rejection rates average over newly drawn sign sequences. Within each sequence the first two columns integrate over complete strings, weighting every eligible prefix by its number of continuations. The third column maximizes over the entire class, including alternative opener identities. The fourth draws and selects complete packets without fixing signs.

| Graph and reference | Uniform | Latest projected close | Best with signs fixed | Best of 64 unrestricted |
|---|---:|---:|---:|---:|
| E graph, full D exact | .05002 | .07714 | .65625 | .96232 (I) |
| E graph, sign-conditional exact | .04144 | .08950 | .99316 | — |
| Sparse, 199 fresh D | .05253 | .09167 | .80924 | .94401 |
| Sparse, sign-conditional exact | .04305 | .09628 | .98763 | — |

G finished all 1,536 draws. Its simultaneous 99% half-width is .04857 rounded up. The full-D optimum with signs fixed varies by graph (34–59 successes in 64). Across these graphs even the lower confidence limit for that optimum exceeds .75, unlike the E graph's upper bound. Yet locally choosing the latest projected close gives only 9.17% detection against full D. The existence of high-scoring orderings tells us little about the chance of reaching them by a local choice.

For the E graph the six simulated rates use simultaneous 99% half-width .05884. The highest possible rejection probability of any rearrangement that starts with D-distributed signs and keeps those signs is therefore at most .7151 at this confidence level for the exact full-D S test. With the sign-conditional test the optimal rearrangement is usually detectable, but even the latest feasible projected rule rarely reaches that optimum.

### Follow-up J — A sharp limit for local choice

Of 71 eligible E closes only **two** have another eligible open label on an unused outgoing edge. At W3 clock 99→100 the edge to 39 strands the remainder, so 40 is forced given the observed prefix and an eligible close. Only W3 26→27 permits two successor labels that can each lead to a complete trail. Reachability, complete trail witnesses and uncontracted determinants reproduce C's weights.

For any adaptive rule preserving each non-close step probability and the total probability of an eligible close, the likelihood ratio at a closing step is at most that total divided by D's probability of the chosen close. When only one choice is feasible this equals one. Multiplying along the observed packet bounds **every such rule's likelihood ratio by 2,067,777/1,039,058 ≈ 1.990**. C achieves the bound. This bound concerns the likelihood of one path. Rules changing the time of a close or the transition graph fall outside it.

In the hub plants every open leaf remains feasible at every leaf return until the terminal filler. Latest-first makes crossings impossible. The only way to have no overlaps is never to open two leaves at once. Until that first overlap there is no contested close, hence the empty probability stays exactly that under D. Enumeration of 1, 6, 90 and 2,520 trails at one through four leaves confirms the empty probabilities 1, 1/3, 1/15 and 1/105 and zero forced mass on crossings. On the full hub graph this rule scores 1 whenever defined. The difference in opportunity explains why hub calibration alone would be misleading.

For reproducibility, the first build helper for the extra shape counter needed an argument-handling fix and the local simulation needed an explicit W550 import path to avoid W536's same-named module. Both were corrected before producing their respective results. The C++ compiler warns about the unused renamed W550 entry point, which is never called. G's completed-sample upper and lower point estimates were recomputed from its saved rows to remove a floating-point rounding discrepancy below 2×10⁻¹⁶. No decision or simulation changed.

## Limits

The decision concerns one directional, pooled test on the 448 unmasked clocks. The 291 pairs share endpoints and histories. The uniform trail null conditions on each oriented transition count and both endpoints, so a mechanism expressed in the choice of graph or in the masked regions can escape it. A negative result here cannot rule out stacks, predict a cipher or identify a language. The previously published Eye count makes this a replication. All sensitivity bounds use their stated graph and selection laws, with 99% simulation bounds simultaneous within each labelled calculation. They provide no additional opportunities to claim a signal. There was no fitted recovery, plaintext candidate, readable output or owner-gate test.

The original rule passed its required calibration. The complete Eye distribution, independent replay, alternate uniform sampler, tests with stack depth held fixed and local-choice bounds exhaust the question posed here. More draws cannot alter the exact Eye comparison. Enumerating all 24 synthetic W3 distributions would refine their individual extreme scores, but their certified attainable tails already settle whether they can reach .05.

## Next

No further run of this diagnostic is warranted on the same nine messages.

WORK_SUMMARY id=W576 verdict=NOTHING readable=no gate=none eye_data=yes minutes=42
