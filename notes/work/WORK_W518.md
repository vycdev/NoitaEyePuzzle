# W518 — Test a pooled preceding-pupil reading rule (Codex worker, GPT-6, 2026-12-12 07:44:25–08:46:28 UTC)

## Result

Training chose a negative association between a zero in the preceding glyph’s third digit and a zero in the next glyph’s middle digit.
The held association reversed direction. Neither reference distribution showed an excess (shuffle p=.583, Euler p=.577).
The training rule recovered 24/24 planted digits, but the full screen detected 0/24 plants and called 0/24 blanks.
No order preserving the held run edges and endpoints can give the required signs in two panels, even with the best digit and direction supplied.
The primary screen is underpowered. It identifies no reading marker and cannot exclude one.

## Test as fixed before running

Fixed 2026-12-12 07:44:52 UTC. I2292-8 and F2292-33 in notes/gather/GATHER_2292.md describe an inconsistently supplied preceding dot (no matching CHECK_2292.md found). Targeted preceding pupil/center, preceding digit, W487 and idea ID searches in notes/IDEAS.md and data/research-map.json found the analogy and no identical screen. WORK_W487.md scored a five-category conditional prediction against a smoothed baseline and proved its sign criterion impossible on these run graphs. Here a shared binary association replaces those predictions. The atlas, split, marginal facts and W487 results are already public. The transfer statistic below is the new question, with no independent holdout claim.

* Reuse scripts/work/W487/screen.py inputs and walk. Check physical triangles against JSON and CSV, drop raw 0, index from 66. Exclude [0,24) and both sides of all 18 A rows. Use only consecutive triples in each remaining run. Train E1,W1,E2,W2,E3,W3 and test E4,W4,E5. Use exact middle glyph (bijective with ascending rank). For preceding canonical digit d=a,b,c count zeros x and next b zeros y, joint zeros h among n triples per middle. Add h−xy/n and variance x(n−x)y(n−y)/(n²(n−1)), zero for singletons. Standardize total by sqrt(total variance), zero if degenerate. Compute separately in training, pooled test and each held panel. Check fixed-margin limits max(0,x+y−n)..min(x,y) and replay with four-cell tables.
* Pick largest absolute training score, first in ties, take its sign (+ at zero). Use signed pooled held score as upper-tail statistic. Require strictly positive signed residuals in at least two individually centered held panels and pass both inclusive plus-one tails with Holm .05 (smaller ≤.025, larger ≤.05). Use 1e−10 tolerance for numerical ties. Refit all three choices and sign in each of 999 N and 999 Euler draws per packet. N shuffles all unmasked cells together within panel, fixing exclusions and rejecting adjacent duplicates including joins. Euler preserves each run's directed bigrams and endpoints.
* Before interpreting the Eyes, run 24 fresh positives, digit i mod 3, first of 256 uniform W487 trails per run maximizing agreement of preceding zero with next b zero, and 24 independent uniform Euler blanks. No retries for weak plants. Report any calls, digit recovery, direction and detection (full pass at intended digit with positive training and pooled held residual). Require ≥18 detections and ≤2 blank calls. Failed controls imply UNCLEAR, otherwise SIGNAL for Eye pass and NOTHING for miss. SHA-256 big-endian W518|arm|case seeds in random.Random with case 0..23 or eye. No key fitting or plaintext trial.

### Follow-up 1 — Exact sign support

Fixed 2026-12-12 07:46:08 UTC after one plant missed the panel check. Enumerate all held orders by edge depletion independently of the sampler, cross-check with directed tree counts and compare every three-digit statistic against exact determinant tables from CSV. Give training an oracle choice of digit and sign. Count how many held paths can give two signed panels and the maximum signed score with and without that condition. Check all 49 packets by independent tables and verify the best-of-256 agreement against W487's exact split-vertex optimizer. This diagnoses the existing decision rule only.

### Follow-up 2 — Is the Euler tail itself attainable?

Fixed 2026-12-12 07:46:47 UTC. Keep the primary graph, score and refit. Calculate the entire Euler-null distribution by counting training winners and signs and crossing with the 16 held paths. Project paths to variable tables of three zero indicators against the next zero. Use W487 contraction counts or direct traversal, require masses match independent tree counts and verify small supports exhaustively. Compare the exact minimum possible inclusive tail (ignoring the panel rule) with .05. If counting is infeasible, bound the mass by sampling with separate uncertainty. No new Eye contrast.

### Follow-up 3 — Does changing the split remove this obstruction?

Fixed 2026-12-12 07:46:47 UTC. Enumerate 84 possible held triples (252 digit choices). Count how many admit two positive or two negative panel residuals under Euler rearrangement, using local margin bounds and exact paths or feasible witnesses. Distinguish attainable from merely bounded. Also test whether two positive panels are possible for all three planted digits, and for ≥2 (two would give only 16 of 24 intended recoveries). Count support only, no choice of new Eye split or inferential tails.

### Follow-up 4 — Test the best possible held score against N

Fixed 2026-12-12 07:48:50 UTC. The best score from the held support, even with free digit and direction, is √2. On 19,999 fresh N draws (arm independent-N, case 0), independently sample via indexed sampling without replacement and compare via four-cell determinants. Test whether the population probability at the ceiling exceeds .05 by a one-sided 99% Hoeffding lower bound. Also report the inclusive tail at the observed score as replication only. On 9,999 fresh Euler draws from W487 cycle popping (independent-E, case 0) compare all six selection frequencies and held score masses with the exact result. Flag any absolute deviation exceeding .025. No substitution into the primary test.

### Follow-up 5 — Could a different six/three allocation rescue calibration?

Fixed 2026-12-12 07:50:09 UTC before inspecting split results. If any split supports the three positive directions in Follow-up 3, quantify the constraint imposed by planting. Under independent per-run best-of-256 draws, use the exact projected counts, grouping routes by agreement. The chance a level wins is the difference of the two cumulative probabilities to power 256. Within that level, first-winner tie breaking retains the conditional uniform law. Convolve within panels. Give training the correct digit and positive direction and ignore both tails. Bound intended detection probability by the probability of two positive held residuals. Use independent packets, eight per feature, to bound the probability of reaching 18/24 by binomial convolution. Repeat for one unbiased draw and the uniform law on agreement maximizers. Check whether any split can attain even .05 probability of meeting the quota under this relaxation. This is a finite design diagnostic, with no new Eye choice.

### Follow-up 6 — Full controls for the sign-feasible designs, synthetic only

Fixed 2026-12-12 07:52:04 UTC. Of 84 splits, 25 permit both required positive panels for all three planted digits (allowing different routes for each digit). Use all 25 on the same fresh 24 best-of-256 positives and 24 uniform reroutings, seeds split-positive and split-blank, 0..23. Use the same rule and 999 N draws per packet (shared across splits within a packet, suffix -N), plus the exact inclusive Euler distribution with refitting for each split from the projection. Report the full 25-way design screen and failure stages. No alternative split on the actual Eyes. If any meet C, take the first passing held triple in lexicographic panel order to a further 96 new positives and 96 new negatives (confirm-positive, confirm-blank, 0..95 with -N and -E) using both original 999-draw Monte Carlo procedures. Require ≥72 intended and ≤8 blank calls in that confirmation. Synthetic design comparisons cannot change the Eye verdict.

### Follow-up 7 — Change edges while retaining every run histogram

Fixed 2026-12-12 07:53:56 UTC. At the primary split, test whether the original directed edges alone explain weak power. Generate 24 new packets, i mod 3, preserving each run's multiset and endpoints. Draw interior glyphs from remaining copies avoiding doubles. From the third onward, restrict where possible to next b zero iff the preceding digit two places back is zero. Keep the end fixed, rejecting a run on dead end or last double (1,000 attempts). No case selection. Measure actual agreement and residuals. Use 24 paired uniform Euler reroutings of these new graphs as negatives. Repeat the full primary decision with the same C thresholds, table replay and both 999-draw nulls, arms hist-source, hist-blank for generation and hist-positive and hist-blank with -N/-E for tests. This probes a stronger common dot effect, without updating the primary verdict.

### Follow-up 8 — Separate pooling from within-panel information

Fixed 2026-12-12 07:54:36 UTC. On the primary held support, decompose each pooled residual into the sum of panel-centered residuals and the remainder from pooling dissimilar panels. As a sensitivity check only, count two-panel feasibility under contributions (x−mean x)(y−mean y) using pooled middle means, and under h_panel−x_panel y_total/n_total. For each fixed held margin table, compute the smallest possible exact one-sided tails under uniformly pairing the two binary columns within each middle, conditional on the trained digit and direction. Include both directions as bounds, no search for a smaller observed p. Check the hypergeometric product by enumerating placements. These are table-space limits without a realizable path requirement. They cannot change either primary tail.

### Follow-up 9 — What survives rerouting in the changed-edge controls?

Fixed 2026-12-12 07:55:52 UTC after the first seven histogram pairs. On all 24 generated graphs enumerate every held trail combination (cap 200,000 per graph, otherwise UNKNOWN). Verify counts by Laplacian and spot check scores by tables. At the planted digit with positive sign, count held scores at or above the plant and how many graphs have a constant such score. Separately try to certify training winner invariance. Allow each middle's feasible binary pairing table to vary independently in each training run. Pool possibilities across runs at that middle, sum extrema of residual and variance separately, and check if the planted digit's positive lower standardized bound beats both rivals' absolute upper bounds. If so the exact held tail is also the full refitted Euler tail. Otherwise make only the supplied-direction statement. No new Eye comparison.

### Follow-up 10 — Independent recombination and replay

Fixed 2026-12-12 08:00:10 UTC. The projected rows show that a variable zero margin at any (middle,digit) belongs to at most one run. Verify this, reconstruct full contingency tables from CSV, and change one run at a time. Convolve additive shifts of exact residuals and variances, then compare signed squared ratios for the refitted tail. Require all primary integer masses and every reference tail for 25 synthetic designs to agree. Reuse projection multiplicities only. Separately replay each synthetic design trial's score, winner, panel count threshold, inclusive Euler tail where exact and call from tables and stored probabilities. This verifies computation, without adding an Eye test.

### Follow-up 11 — Can the statistic transfer to unseen middle glyphs?

Fixed 2026-12-12 08:02:49 UTC. A separate pipeline control on the original run lengths and split, replacing every unmasked glyph. Use 24 independently partitioned charts, d=i mod 3. Reserve 16 values for held runs and use only the remaining 67 for training runs. Balance the reserved chart on d zero vs b zero (2 both, 6 d alone, 6 b alone, 2 neither, or 8 of each b class if d=b). Use uniform legal first two choices, then with .90 probability require b zero iff the value two back has d zero, otherwise require the inverse. Choose uniformly in that class excluding doubles and fixed seam collisions. Keep original masked cells. Compare with 24 uniform Euler reroutings on the new graphs. Use original C, signs, 999-draw tails with N using the new unmasked inventories, independent table replay. Arms novel-source, novel-blank, novel-positive and novel-blank with -N/-E. Verify no tested middle is shared. These deliberately concentrated, noisy synthetic charts test the possibility of transfer, without preserving the observed histograms or changing the primary rule.

## What was run

Python 3.9.6 standard library, at most two single-thread jobs. From the repository root create results/work/W518/, then run `python3 -B scripts/work/W518/COMMAND` in the order below. Receipts under results/work/W518/ are JSON. Runtimes in elapsed seconds overlap. Reused W487 screen, support, project, optimal and calibration functions read only the named E and A inputs here. The other helper probe.py identifies variable vertices using single-vertex contractions. The primary generator visits panels and runs in natural order, uses a fresh stream per arm and case, draws the packet once, then N and Euler nulls independently. N reshuffles the unmasked list in place until accepted per panel. Euler samples labelled exits using W487's terminal-rooted last-exit tree and shuffles other exits. Every unlabelled path has the same number of parallel-edge labellings. The six primary seed namespaces for the nulls append -N and -E to positive, blank or eye. Generation uses positive and blank. Case eye is literal. Indices 0,1,2 denote a,b,c. The five stored null order statistics have zero-based indices 0,499,949,974,998. No text was generated or selected for reading.

| COMMAND | Receipt | Seconds |
|---|---|---:|
| main.py positive blank eye | positive, blank, eye | 170.80, 154.27, 6.34 |
| replay.py support then replay.py verify | support, verify | 0.13, 14.53 |
| projection.py then exact.py | projection, exact | 250.42, 2.28 |
| audit.py | audit | 127.61 |
| design.py | design | 1.08 |
| splits.py refs | refs | 14.97 |
| hist.py | hist | 307.71 |
| pooling.py then retention.py | pooling, retention | 0.13, 4.11 |
| recount.py mass | recount-mass | 57.04 |
| novel.py then conditional.py | novel, conditional | 407.36, 286.70 |
| ceiling.py | ceiling | 92.48 |
| splits.py split then recount.py split | split, recount-split | 1860.89, 18.62 |
| splits.py confirm then recount.py confirm | confirm, recount-confirm | 1274.46, 44.60 |
| predict.py | predict | 82.78 |

## Results

### Fixed split

The physical triangles and CSV agree on 1,036 glyphs. The 1,027 body values give the expected 83-label chart. After masking, 19 runs give 341 training triples (45,17,27,75,80,97) and 70 held triples (39,14,17). Values in table keys below are glyphs, not ranks. Only middles with both columns varying contribute variance. The bounds in this table are unstandardized and allow arbitrary pairings of the two margins.

| d | Informative middles train / held | Train residual [min,max] | Train Z | Held residual [min,max] | Held Z | E4, W4, E5 residuals |
|---|---:|---:|---:|---:|---:|---|
| a | 38 / 1 | −2.208 [−21.208,26.792] | −.7165 | 2/3 [−1/3,2/3] | 1.4142 | 1/2, 0, 0 |
| b | 29 / 1 | 1.626 [−13.374,22.626] | .6191 | −1/3 [−1/3,2/3] | −.7071 | 0, 0, −1/2 |
| c | 31 / 2 | −2.822 [−14.822,24.178] | −1.0281 | 1/6 [−5/6,7/6] | .2425 | 1/2, 0, 0 |

Training selected **c negative**. Signed held Z = **−1/√17**, with zero supporting panels. All three raw associations changed sign. Inclusive exceedances were 582/999 under N and 576/999 under Euler, giving .583 and .577. Neither passes Holm. The independent CSV route rebuilt the masks and all four cells A,B,C,D (joint zero, preceding only, next only, neither), computing (AD−BC)/n and the product of four margins divided by n²(n−1). It reproduced scores, bounds and informative counts for the Eyes and all 48 primary controls to 1e−12.

| Planted digit | Intended training digit and positive sign | Positive direction both sides | Signed held Z | N p range | Euler p range | Detections |
|---|---:|---:|---:|---:|---:|---:|
| a | 8/8 | 8/8 | 1.4142 | .081–.105 | .002–.009 | 0 |
| b | 8/8 | 0/8 | −.7071 | .725–.778 | .628–.673 | 0 |
| c | 8/8 | 8/8 | .2425 | .399–.441 | .513–.554 | 0 |

Unbiased reroutings gave 0/24 calls. For each of the 57 run-by-digit combinations, W487's split-vertex optimizer paired arrival and departure types and required connected support, with an actual Euler witness. Direct enumeration agreed for runs with fewer than 10,000 paths. The 256-draw procedure reached the exact held agreement maximum in 24/24 cases and the training maximum in 19/24. Five a cases missed two training agreements each. Even perfect optimization cannot fix the panel condition.

### What the graph and margins permit (Follow-ups 1, 2, 4, 8, 10)

The seven held runs have 8,1,1,1,1,1,2 possible paths. Traversing residual edges and checking connectivity gives the same cardinalities as the directed tree formula. Of the 16 combinations, eight give the table above and eight change only a's E4 residual to −1/2 and pooled a score to −1/√2. **No digit in either direction has two supporting panels on any path**, even with advance knowledge of the held order.

Only middle 54 matters for a, 63 for b, and 19 and 60 for c. Each has one zero in each column, among 3, 3, 2 and 3 triples respectively. Uniformly pairing columns within middle, the smallest possible inclusive one-sided probabilities (negative, positive) are (2/3,1/3), (2/3,1/3), (1/3,1/6). Multiplying extreme hypergeometric masses agrees with enumerating placements. Even arbitrary table permutations have insufficient resolution under that conditional comparison.

The difference between pooled and summed local residuals is 1/6, 1/6, −1/3 for a,b,c on every held path. Crediting panels by both pooled means would allow two positive contributions for a on eight paths and c on all 16. For c these are 11/36, −1/4, 1/9, so the selected negative direction still has only one. Using only the pooled outcome mean gives at most one supporting panel for any digit. These sensitivity checks leave the pooled statistic and both p values unchanged.

For the exact Euler calculation, close each run via a sentinel. Enumerate labelled incoming-to-outgoing pairings at vertices where binary tables can vary. Contract those routes, discard stranded cycles, and count remaining circuits by a directed Laplacian minor times the product of (outdegree−1)! over free vertices. Divide by the factorials of original parallel multiplicities. Total masses matched independent full-run tree counts and projected frequencies matched complete traversal for 17 small runs. The two large runs have 1,387,968 and 92,759,007,168 paths. Convolving changes in joint totals and zero margins gives 11,904 training states. Comparing exact squared scores with signs retained gives no training winner ties. A second calculation added full-table residual and variance shifts per run, possible because no two runs change the same margin at a given middle and digit. It matched every primary integer mass and all 25 design reference distributions, conditional on the same projection multiplicities.

Of **48,695,111,345,162,444,718,735,360** joint orders, the exact upper tail at −1/√17 is **.57724251**. At the maximum possible score √2, Euler can reach .00443522 because the a-positive training selection is rare. The independent 9,999 cycle-popped trials gave .5731 at the observed score, with maximum selection or score frequency error .003613. The independent 19,999 N trials gave .61135 at the observed score. **1,870** reached even √2 (plus-one .09355). Subtracting √(log(100)/(2·19,999)) from the raw proportion gives a one-sided 99% lower bound of **.08277**. This population-tail check concerns N for the original graph inventories. It is separate from the deterministic sign obstruction.

### Split sensitivity (Follow-ups 3, 5, 6, 10)

Of 84 splits, 65, 34 and 50 allow two positive panels for a,b,c respectively. The same counts hold for negative signs, with different splits. For positive signs, 19 splits allow zero digits, 6 allow one, 34 allow two and **25 allow all three**. Routes for separate planted digits may differ. The other 59 splits cannot reach 18 intended detections even under oracle training.

For individual panel success probabilities x,y,z the two-panel probability is xy+yz+xz−2xyz. Exact agreement-level masses and this formula precede floating-point quota convolution. Under one unbiased draw the largest relaxed quota probability is .005723. With 256 draws or uniform agreement maximizers it rounds to one on all 25 feasible designs. This relaxation ignores selection and both null tails.

Adding correct positive training selection and the exact .05 Euler cutoff to the calculation, **12/25** designs have at most .05 chance of meeting the positive quota even before N and panel signs (Follow-up 13). For example, with E1,W1,W3 held, c is virtually always selected on c plants but almost never beats the Euler cutoff. With E2,W2,E3 held, c-positive cannot win training at all. An initial assertion assumed every supplied choice appeared in the refitted distribution. The corrected calculation verifies zero training mass whenever a supplied outcome is absent and assigns zero detection probability to an impossible selection. The calculation uses disjoint train and test run draws and assigns omitted rounding mass to success on each side.

The following 25-design screen uses synthetic orders only. Each column counts cases out of 24. Correct refers to training selection of the intended digit with positive sign. N and Euler count marginal p≤.05 at the selected score. The last two columns include both tails and signs. All 1,200 synthetic trials passed the table replay. Designs share cases. The table is a control comparison, with no claims of significance across designs.

| Held triple | Correct | N | Euler | Detected | Blank calls |
|---|---:|---:|---:|---:|---:|
| E1, W1, W2 | 23 | 8 | 23 | 8 | 0 |
| E1, W1, W3 | 24 | 11 | 13 | 5 | 1 |
| E1, E2, W2 | 21 | 21 | 21 | 21 | 0 |
| E1, E2, E3 | 16 | 10 | 16 | 10 | 0 |
| E1, E2, W3 | 21 | 9 | 21 | 9 | 0 |
| E1, W2, E3 | 16 | 15 | 16 | 15 | 1 |
| E1, W2, W3 | 24 | 17 | 16 | 16 | 0 |
| E1, W2, E4 | 12 | 12 | 16 | 12 | 0 |
| E1, W2, W4 | 21 | 14 | 21 | 14 | 0 |
| E1, W2, E5 | 23 | 23 | 23 | 23 | 0 |
| E1, E3, W3 | 19 | 10 | 11 | 10 | 0 |
| E1, E3, E4 | 23 | 16 | 23 | 15 | 0 |
| E1, W3, E4 | 23 | 16 | 16 | 16 | 1 |
| E1, W3, W4 | 15 | 7 | 7 | 7 | 1 |
| E1, W3, E5 | 24 | 8 | 8 | 8 | 0 |
| W1, W2, W3 | 20 | 12 | 17 | 12 | 0 |
| E2, W2, E3 | 16 | 7 | 16 | 7 | 0 |
| E2, W2, W3 | 20 | 16 | 17 | 16 | 2 |
| E2, E3, W3 | 8 | 0 | 8 | 0 | 0 |
| W2, E3, W3 | 8 | 8 | 9 | 8 | 0 |
| W2, E3, E4 | 19 | 11 | 11 | 11 | 1 |
| W2, W3, E4 | 8 | 1 | 8 | 1 | 0 |
| W2, W3, W4 | 24 | 13 | 24 | 13 | 0 |
| W2, W3, E5 | 20 | 17 | 20 | 17 | 0 |
| E3, W3, E4 | 23 | 8 | 23 | 8 | 0 |

Two designs passed the initial control screen. E1,E2,W2 gave 8,8,5 intended detections by digit. E1,W2,E5 gave 8,8,7. The first in panel order went to confirmation. No alternative split was used for Eye inference.

**Confirmation prediction (Follow-up 14).** For the selected design, Z levels 2.09724, 1.99885 and 2.09984 gave exact Euler tails .001529, .001873 and .001390. Independent N exceeded or tied them 362, 451 and 361 times respectively in 19,999 draws. One-sided binomial upper limits with error .01/3 per level were .02082, .02556, .02076 (rounded up). With 999 draws at each null, at most 24 Euler and 49 N exceedances suffice. Combining the conditional binomial probabilities with the selection, score and sign bounds gives per-digit detection probability intervals [.98094,.99630], [.86975,.86977], [.35716,.35717]. Convolution yields **.4030–.4585** for reaching 72 positives with simultaneous 99% coverage over N sampling. Failure to select c in training accounts for most expected losses. This calculation assumes independent random draws and is specific to the stated planting procedure.

**Fresh confirmation.** E1,E2,W2 held met the synthetic threshold exactly with **72/96 intended detections** (32/32 a, 30/32 b, 10/32 c) and **0/96 blank calls**. All 96 plants had positive pooled residuals for the intended digit on both sides. Training selected the intended positive feature in 72 cases. The selected feature had supporting panels in 76, N p≤.05 in 72, Euler p≤.05 in 73 and both Holm tails in 72. All 192 independent table replays matched. A numerical cross-check against the already computed exact inclusive Euler tails changed zero calls. The imbalance across digits and predicted quota probability limit how reliably this design works. This confirmation concerns reordered graphs only.

### New edges at the original split (Follow-ups 7, 9)

The new histogram-matched plants agreed on 7,488/8,184 training and 1,454/1,680 held triples. At most four attempts were needed per run. All 24 selected the correct training digit and direction and realized positive pooled effects on both sides. Thirteen had the panel signs, 18 passed N at .05, 17 at .025, and **none passed Euler** (minimum .133). The paired blanks retained 7,078 training and 1,433 held agreements. All 24 still selected the planted digit with positive sign. Seventeen had N p≤.05, 12 had N p≤.025 and none passed jointly.

Exhaustive held path counts were 2–16 per new graph. At the planted digit, 10 graphs had one held score, 10 had two, three had three and one had four. Even with the correct digit supplied, the smallest exact upper tail at the plant was 1/8. For 18 graphs, summing per-middle extrema after relaxing joint routing constraints proved the weakest intended training Z exceeded both rivals' strongest absolute Z. Thus the corresponding tails include full refitting exactly. On the other six this certificate is inconclusive. The primary interpretation does not rely on that bound.

### Follow-up 12 — Resolve the four disjoint-chart control errors

Fixed 2026-12-12 08:10:21 UTC. The disjoint-chart arm failed the blank cutoff by one. Keep this failure. For blanks 6,10,23 and plant 19, enumerate all held paths per run by DFS (largest run 1,969,920 orders). Group by second and penultimate glyph and total joint counts, sufficient since fixed bigrams and endpoints determine all other margins. Verify totals by directed tree counts. Compute exact held exceedance probabilities conditional on each possible training choice. Mix by 9,999 fresh training refits using cycle popping (novel-audit, case i). Give a simultaneous 99% bound on each mixture by bounding the chance of any training choice other than the observed one, using a one-sided binomial upper limit at .01/4. Compare with .05 only as a check of Monte Carlo sensitivity. No regrading.

### Follow-up 13 — Separate training failure from the Euler cutoff

Fixed 2026-12-12 08:16:01 UTC before split summaries. For all 25 feasible designs use the best-of-256 law to compute the chance of intended positive training selection and independently of held positive score passing the exact refitted Euler .05 threshold at that choice. Ignore N and panel signs, so their product bounds intended detection from above. Convert by the 8+8+8 quota calculation to assess whether any designs have at most .05 chance of meeting the positive quota even with those two concessions. Down-round each projected probability to an integer multiple of 2⁻⁶⁴ and charge all omitted probability as success. Use exact integer comparisons at the Euler cutoff. Report which stage limits power, without changing eligibility or the confirmation choice.

### Disjoint middle inventories (Follow-ups 11, 12)

There were 65–67 distinct training middles and 15–16 held middles, with zero overlap in every packet. The noisy common instruction was recovered with the correct digit and direction on all 24. Plants gave 7,354/8,184 and 1,540/1,680 agreements, and **23/24 intended detections**. Their paired Euler blanks still gave 6,704 and 1,371 agreements and selected the same digit and sign in 24/24. All 24 blanks passed N at .025. **Three** passed both tails and signs, above the limit of two. This stronger synthetic check failed calibration despite high sensitivity.

The observed training choice persisted in 9,999/9,999 fresh refits in each of the four error cases. For a held run with fixed directed edges, omitting the first edge's destination from the outcome margin and the last edge's source from the preceding margin leaves the internal triples' margins. Thus second and penultimate glyphs plus joint counts suffice. Complete grouped enumeration and the simultaneous 99% selection-error bound gave the following Euler checks. Limits are rounded outward.

| Case | Held paths | Conditional exceedances | Refitted probability interval |
|---|---:|---:|---:|
| Blank 6 | 5,738,496 | 261,008 | [.04545,.04549] |
| Blank 10 | 31,518,720 | 940,032 | [.02980,.02983] |
| Blank 23 | 4,064,256 | 143,328 | [.03524,.03527] |
| Positive 19 | 4,147,200 | 829,440 | [.19988,.20000] |

These errors survived higher precision. A three-call batch does not by itself establish excess population false positives. Rerouting can retain much of the planted dependence in the edges, especially when middle glyphs are sparse.

### Follow-up 14 — Predict the confirmation's positive quota before inspecting it

Fixed 2026-12-12 08:24:34 UTC. For the selected E1,E2,W2 design, use the probability of correct positive training selection as an upper bound on intended detection. For a lower bound require also the held Z to reach the common successful level in the split screen for that digit and two supporting panels. Bound the intersection by subtracting panel failure probability, using exact per-panel masses. For these levels use exact Euler tail probabilities and simultaneous 99% binomial upper bounds on N from 19,999 independent shuffles (confirm-audit, case 0, independent sampler and table score). Require Euler Monte Carlo p≤.025 and N Monte Carlo p≤.05, independent given a packet. Convert to chances of ≥72 detections in 32 draws per digit by binomial convolution. These are probability bounds for the synthetic positive arm only. They neither replace the predeclared confirmation nor certify the negative arm.

## Limits

* UNCLEAR for the preceding-pupil claim. The prescribed positive controls fail structurally on these held runs. Additional reroutings or stronger training cannot create a second informative panel. This result leaves open a noisy reading rule, other markers and other frames.
* The variance is a fixed-margin scale. Overlapping triples need not be independent. The primary evidence uses packet-level randomization. N conditions on masks and panel counts, while the much narrower Euler reference also fixes run endpoints and directed edges. The controlled sources illustrate how much dependence can survive this conditioning.
* The 25-way design screen and its fresh confirmation concern synthetic reorders of published graphs. No fresh Eye panels, plaintext, fitted keys, gate credit or new cipher signal follow. The actual held split was never changed. The 14 follow-ups diagnose the same statistic, with no extra Eye decision rule.

## Next

No further W518 run recommended. All 16 held paths and every six/three allocation have been checked for the sign obstruction. A different target or new independent panels would be needed to change the primary inference.

WORK_SUMMARY id=W518 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=62
