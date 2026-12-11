# W456 — Distinguish line-anchored repeat suppression from stream suppression (Codex worker, GPT-6, 2026-12-11T21:29:26Z–2026-12-11T21:58:08Z UTC)

## Result

After the first 24 cells, 12 of 74 short first returns crossed native joins. The strongest native contrast came from a single lag-2 crossing and was ordinary under shifts (p=.470) and legal shuffles (p=.5425).
The test distinguished 22 of 24 hard reset/stream pairs. Both recasts had higher peaks, but their shared lag-3 concentration weakened after collapsing copied paths.
Three within-row lag-2 returns contradict a strict two-cell or longer ban. Softer suppression remains possible. Under an eight-cell online model with half-weight repeats, even a detector given the rule has at most 66.9% power at 5% size.
The supported comparisons give no native lead. The requested full grid is UNCLEAR because five recast cells have no within-line exposure.

## Test as fixed before running

Frozen 2026-12-11T21:30:26Z. I2298-6 and F2298-34 suggest changing the line width, I2295-4 suggests a short window. Step 1248 counted gaps and hazards with shared openings collapsed, step 1824 tested copy ends and forks, W390 tested simultaneous seam proximity on paired copy columns. Targeted searches of IDEAS and research-map found no identical test. Those all-panel facts and the saved gap format are known. The unmeasured prediction is excess **first** returns crossing actual row-pair joins relative to paths of the same lag inside a pair.

Read trigrams.csv in engine order E1,W1,...,E5 and independently reconstruct from messages.json. Remove one framing trigram per panel. Index bodies from 0, keep both endpoints ≥24, no wrap. Native edges mark the first cell of a new pair. Recasts mark positive multiples of 6 or 7 in original body coordinates. For d=2…8 count all starts with an endpoint, first hits (matching endpoints without that label between), and at-risk starts (no intervening match to start). Cross if any mark in (start,end]. Audit full bodies and prefix-trie pooling against results/retspec_1248_20261110/GAPS.csv.

For each lag use hit fractions per exposed path, cross minus within. Compare via the standardized excess (X−Kc/N) / sqrt(K(c/N)(1−c/N)(N−K)/(N−1)), with X crossing hits, K total hits, c crossing exposures of N. Constant hits give score zero. Use the maximum of seven native scores, upper tail with ties and add one to numerator and denominator. Require a positive peak, strictly larger native maximum than each recast on that recast's shared support, and p≤.05 separately against both references. Recasts have **no inside paths by construction** for d≥width. Show these as undefined, compare d=2…5 and 2…6 respectively, and retain UNCLEAR for the full requested grid if any exposure is zero. No imputed zeros.

Use 999 shifts with independent uniform offsets per suffix modulo suffix length, translating all native marks together in each panel (a mark at suffix start is unused). Keep paths fixed. Separately use 399 uniform independent suffix permutations per panel by rejection of all doubles including at the join, keeping initial 24 and panel histograms. Seed Python Random 45601 and 45602 respectively for Eyes. Run the same decision on 24 pairs of independent synthetic nine-panel sets (seed 45603 for plants, 45604 for reference draws). Uniform 83 labels excluding last eight within row or continuously, always forbid adjacent doubles across seams. Generate entire bodies at observed lengths, require pooled full coverage. Count a correct distinction only when the reset passes the supported test and the stream fails. Require ≥18/24, else UNCLEAR. No readable-text test or key inference.

### Follow-up A · simultaneous recast hits, fixed 2026-12-11T21:33:02Z

Eight of nine lag-3 hits cross each artificial layout. Seven cross both, including an identical E1/W1 event. Check this exploratory observation against a menu of **all** nonempty subsets of the three layouts with common exposure at a given lag (16 singles, 13 pairs, 4 triples). For each lag count paths crossing every selected layout versus all remaining paths. Use the smallest inclusive hypergeometric upper tail across 33 cells as a ranking statistic only. Empty classes get rank 1. Recompute menu minima under all 546 common translations modulo lcm(26,6,7), retaining all between-panel alignments, and 19,999 independent translations by opening group (E1/W1/E2, W2, E3/W3, E4/W4/E5), seed 45611. Native starts are 25 mod 26, both recasts 0. Additionally use 4,999 new legal panel shuffles as above, seed 45612. Require menu p≤.05 in all three for an exploratory lead, inclusive ranks with observed added only for Monte Carlo. Replay the winning cell by direct endpoints and exact integer combinations. No change to native decision.

### Follow-up B · copy dependence, fixed 2026-12-11T21:34:17Z

A passed its exploratory thresholds. The first six lag-3 paths come from E1/W1/E2. The [frozen atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) links some of these directly. Check whether the recast finding survives giving each linked path family just one vote. At each lag join **all** exposed paths (including misses) entirely carried by the same P01–P18 alignment to their paired paths. Also join literally identical full paths at identical body coordinates across panels in the same block. Use two conservative blocks E1/W1/E2 and the remaining panels so both atlas and opening relatives move together. Verify equal hit status on each component. Use the lexicographically earliest panel/start as representative, then the latest separately, and a third check discarding all nonsingleton components. Also check raw counts. Apply A's full 33-cell rank to each view over all 546² independent two-block translations, counting ties. Require the 6+7 lag-3 cell itself to pass .05 against each full menu to call this copy-robust. Show its support by block and component. Independently replay the lag-3 component graph and all translated winning counts. This retrospective stress test supplies no fresh validation.

### Follow-up C · pooled windows and conditional sensitivity, fixed 2026-12-11T21:35:32Z

The hard control is extreme and single-lag peaks may miss a broad weak effect. Keep all observed paths and use two atlas/opening blocks as in B. For each layout and each memory limit m=2…8 count H, the number of crossing first hits for d=2…m. Lags ≥ recast width add constants and give no further contrast, so drop duplicate windows. Exhaust all w² pairs of phase shifts. Standardize each H by its own exact orbit mean and population SD, use zero for constant H, and compare the largest standardized value with its inclusive exact orbit (7 native, 4 and 5 recast windows). Require native p≤.05, strictly higher peak than each recast, and at least .75 conditional power at fourfold weight per additional hit for m=8. Also repeat on first representatives from B. Require both views. Common-period translations preserve cross-panel dependence inside blocks. They allow periodic starts before the first observed mark.

Estimate sensitivity on the same orbit by assigning phase pairs probability proportional to wgt^H at each memory limit. Compute power of the menu test for wgt=1,1.5,2,3,4,8,16 and the infinite limit. Invert P(H≤observed) at .05 to give individual one-sided upper limits and at .05/7 for simultaneous native limits. These concern phase weighting conditional on the paths, not a generator's penalty. Verify via convolution of separate block histograms and direct phase enumeration with physical paths. Use a matched first-hit risk denominator check as a separate descriptive replay of the original seven-lag native maximum, retaining the original shift offsets and shuffles and comparing both recasts on shared support.

### Follow-up D · realizable, spectrum-matched controls, fixed 2026-12-11T21:36:42Z

Shifting masks can move a mark onto the censored boundary. Panel shuffles destroy the gap spectrum. Use the complete cyclic orbit of each actual suffix, retaining just origins that reproduce its exact seven suffix first-hit totals, maintain no doubles throughout the body, and keep the original first 24, length and histogram. Weight duplicate rotations by multiplicity. Give each panel an independent uniform legal origin. Repeat under the stricter condition that all **full-body** first-hit totals through eight also agree, including paths from the fixed prefix. Neither reference preserves cross-panel alignments, so use B and C for that dependence question. For both, compute the exact inclusive upper tail at the original native maximum by convolution of panel crossing vectors (cap at threshold and absorb successes), independently check by 99,999 simulated legal tuples per reference (45621, 45622, tolerance .01). Compare both recasts and lag-3 6+7 joint hits descriptively, and give the exact p for pooled native H at m=8. Require both native maximum tails ≤.05 for corroboration only. Verify legal sets via a second implementation using event bits and last occurrences. If a panel has only the identity, retain it and disclose. No inference from impossible rerolls.

### Follow-up E · match all seven return counts per panel, fixed 2026-12-11T21:38:30Z

The hard continuous plants have zero short returns. The more demanding question is whether the test recognizes a seam effect at identical short-return totals. Condition on the 63 observed suffix counts (9 panels × 7 lags). A schedule is a set of directed arcs i→i+d inside the suffix with those counts, distinct starts and distinct ends. Chains may continue through an endpoint. Weight a schedule by q^H, H the total crossing hits. q=1 has no preference for joins. At q>1 an otherwise identical placement across a native join has q times the weight of an inside placement. This conditions on the entire pooled gap profile by panel and models a graded preference, without fitting any key. It is an abstract law on feasible schedules, not uniform words and not a model of copying.

Compute the pooled H distribution exactly by a left-to-right integer dynamic program tracking occupied endpoints, counts used and H. Check against exhaustive short schedules and independent sampling. Use the inclusive upper tail at q=1 as one diagnostic of native enrichment, and invert the lower tail at .05 to bound q. Calculate exact power of the largest nonrandomized upper-tail rejection region of size ≤.05 for q=1,1.5,2,3,4,8. Require ≥.75 power at q=4 and p≤.05 to corroborate the primary.

At each of those six fixed weights generate 256 independent 83-label cases. Sample each lag's subset with exact product weights by crossing count then uniform subsets, reject whole panel schedules with endpoint or start conflicts. Render in order by copying at scheduled endpoints and otherwise drawing outside the previous eight suffix labels, also forbidding a double at the prefix join. Keep the 24-cell openings and redraw the rendering until all 83 labels occur. Check every schedule by direct previous occurrences. Use the entire original decision including both references, applying the supported-width rule. Each index i=0…255 uses independent Python Random seeds 45630000+10000j+10i+t (weight index j from 0, t=0 sampling, 1 shifts, 2 shuffles). Compare calls to the exact pooled test and report sampling intervals. Require ≤.10 null call rate and ≥.75 q=4 calls to describe the original test as sensitive on this harder contrast. Require simulated mean H within five standard errors of each exact mean. No tuning or replacement of the primary. Keep only compact counts and call diagnostics.

### Follow-up F · hold registered passages constant, fixed 2026-12-11T21:40:20Z

E drops copied-text dependence. Keep every observed label in the 18 atlas intervals and first 24 cells. Close these protected positions under all full-body first-return arcs of lag ≤8 in both directions. Fix those chains and disallow new incident arcs. Compute E's exact law on remaining suffix vertices with each free count fixed by panel and lag. This stronger conditioning fixes the atlas interior and some flanks, including all paths tied to the prefix. Verify each panel has ≥9 labels unused among protected positions, or report only an abstract schedule law for that panel. Verify full coverage is achievable by assigning missing labels to distinct free chain roots. Show observed/expected free crossings, threshold, upper tail, power and q bound as in E. Same corroboration rule. Compare recasts by the same pooled free counts on shared-support lags only (diagnostic). Replay E independently by iterating endpoints and tracking unavailable predecessors, and compare the protected counts to direct enumeration on short cases. Replay F also in reverse, requiring every coefficient to agree.

### Follow-up G · how detectable is a true soft memory reset?

Fixed 2026-12-11T21:44:23Z. E and F condition on counts and are not online encoders. Make one final, synthetic-only power check with a genuine finite-memory rule. At each draw give the previous label zero weight. Give any other label present in the last m suffix cells weight r instead of 1, either continuously or only since the most recent native join. Keep the 24 prefix cells, begin memory at 24 with the adjacency check, and use all 83 ranks without conditioning on realized coverage. At m=2…8 and r=0, .25, .5, .75, .9, bound the power of **any** detector of size .05 for these two known simple laws. Multiply lower bounds on the per-step Hellinger affinities over all histories and apply the two-outcome bound. Give exact hard-rule power separately from support inclusion. A bound below .75 certifies insufficient power in that setting only. No extra Eye test.

At m=8 for the four positive weights also estimate power of the full-word likelihood ratio using 1,999 fresh stream calibrations and 2,048 held-out stream and 2,048 reset packets per weight. Use inclusive add-one rank ≤.05, Random seed 45650+j for j=1…4 in increasing r order. Check direct normalization over 83 labels on one case of each law per weight and enumerate small hard cases exactly. Report rates with Wilson intervals. This oracle supplies the rule, the strength and the true boundaries, and makes no demand on recasts.

### Follow-up G refinement · a tighter bound at the decision boundary

Fixed 2026-12-11T21:56:10Z after observing the .617 power estimate and .818 ceiling for m=8, r=.5. The gap straddles the .75 criterion. On the same 28 positive-weight geometries, dominate each conditional reset/stream likelihood ratio by a mean-one two-point variable spanning its extreme possible values. For the independent product, group outcomes by number of high factors. Within each group, replace the product by a mixture at its minimum and maximum preserving the mean. Compute the maximum power at size 1/20 of that dominating experiment in rational arithmetic. Verify the construction against exact short-word enumeration. Retain the smaller proven ceiling. Report whether it puts the half-weight eight-cell rule below .75. This is a refinement of G only, no further Eye measurements.

## What was run

From the repository root with system Python 3.9.6, standard library only. The PATH had no `python` alias and `python3` lacked NumPy. Times below are elapsed seconds measured in process. Run each line in order, or run the two matched batches concurrently. Scripts write only compact receipts under [results/work/W456](../../results/work/W456/).

```sh
python3 -B scripts/work/W456/screen.py
python3 -B scripts/work/W456/replay.py
python3 -B scripts/work/W456/recast.py
python3 -B scripts/work/W456/dependence.py
python3 -B scripts/work/W456/pool.py
python3 -B scripts/work/W456/orbit.py
python3 -B scripts/work/W456/exact.py
python3 -B scripts/work/W456/matched.py 0 2 4
python3 -B scripts/work/W456/matched.py 1 3 5
python3 -B scripts/work/W456/protect.py
python3 -B scripts/work/W456/check.py
python3 -B scripts/work/W456/oracle.py
python3 -B scripts/work/W456/envelope.py
python3 -B scripts/work/W456/bounds_check.py
```

The first plant implementation kept the last label of the previous row in memory past the first cell. I caught this during the initial run (51.82 s), corrected it to enforce adjacency only at the join and regenerated the controls from the specified seeds. The discarded version distinguished 21/24. Eye measurements were identical. The corrected screen took 52.00 s and replay 19.33 s. A–D took 22.20, 16.08, 3.85 and 43.83 s respectively. The E counting pass took 6.64 s.

## Results

### Native joins and the two recasts

The physical reader combined staggered row triples directly and agreed with every JSON value and all 1,027 CSV body values. All 34 native seams start at body coordinates 25, 51, 77, 103 or 129 where present. Only one pre-seam cell survives at the first join. The 811 retained cells give 5,362 eligible paths. The trie audit counted an endpoint only at its first distinct prefix, recovering 918 nodes. All five count fields in all 400 body and pooled rows of GAPS.csv agreed, including raw counts, first events and risk. The historical pooled lag-2/3/4 equalities are 5/9/24. This screen drops paths that start before 24 and counts only the first matching endpoint.

Each cell below gives hits/exposures. The final column is the native standardized contrast. See [counts.csv](../../results/work/W456/counts.csv) for all differences and risk denominators and [paths.csv](../../results/work/W456/paths.csv) for every first hit.

| Lag | Native inside | Native across | 6 inside | 6 across | 7 inside | 7 across | Native score |
|---:|---:|---:|---:|---:|---:|---:|---:|
|2|3/734|1/59|4/535|0/258|2/566|2/227|1.341|
|3|8/700|1/84|1/398|8/386|1/444|8/340|0.039|
|4|17/666|4/109|9/263|12/512|10/324|11/451|0.665|
|5|8/632|1/134|0/130|9/636|3/215|6/551|−0.507|
|6|9/598|2/159|0/0|11/757|0/107|11/650|−0.231|
|7|10/564|2/184|0/0|12/748|0/0|12/748|−0.643|
|8|7/531|1/208|0/0|8/739|0/0|8/739|−0.989|

The primary peak comes from **one** crossing at W3 positions 75→77, label 37. The same lag has three inside hits (E3 26→28, W3 25→27 and 93→95). These rule out a deterministic ban on repeats within the last two or more cells of a native row, and also the corresponding continuous ban, on these exact symbols and coordinates. They cannot distinguish softer penalties.

The native peak 1.341 loses on both common supports to 2.392 and 2.770 at lag 3. Of 999 shifts, 469 attained or exceeded it. Of 399 legal shuffles, 216 did. **p=.470 and .5425** respectively after the seven-lag search. The independent physical replay used explicit boundary membership and intervening-label scans for every trial and obtained the same two tail counts. Conditioning the denominator on survival to each lag gave identical maximum and tails. Totals were 12/937 across and 62/4,425 inside, with 873 and 4,282 paths at risk respectively. Different lag mixes make the totals descriptive.

[Hard controls](../../results/work/W456/screen.json) distinguished **22/24** pairs. Every continuous plant produced zero short hits. Reset cases 8 and 16 missed the histogram-shuffle threshold (.105 and .0725). No stream case passed. The replay checked full coverage, every forbidden pair and all 48 native peaks. This meets the hard-effect criterion on the supported grid. Five absent denominators prevent a full-grid distinction.

### Follow-up A and B results · why the recasts look stronger

The [33-cell menu](../../results/work/W456/recast.json) selected lag 3 crossing **both** 6 and 7. Seven hits fell in 175 of 784 paths. Its ranking tail was .000595. The menu-adjusted results were 15/546=.02747 for common phase, 278/20,000=.01390 for group phases and 16/5,000=.00320 for panel shuffles. Direct floor division and the complementary hypergeometric sum agreed at all 546 phases for this cell. This exploratory concentration concerns artificial partitions.

[Dependence check](../../results/work/W456/dependence.json) found a single linked family at E1 starts 41 and 69, W1 starts 41 and 71 and E2 starts 46 and 81. Five cross both grids. Membership follows from the atlas alignments and identical E1/W1 strings at 41. The other starts are W2 95, E3 102 and W3 118. Counting every member gives a small tail even when the first three panels move as one. Giving the family one vote removes that result.

| View | Joint hits / total hits | Joint paths / paths | Full menu tail out of 298,116 | p |
|---|---:|---:|---:|---:|
|All|7/9|175/784|5,664|.0190|
|First representative|3/4|114/545|51,144|.1716|
|Last representative|3/4|120/545|86,668|.2907|
|Singletons|2/3|93/440|233,266|.7825|

The second implementation merged labels by interval membership and verified all lag-3 phase counts. The recast finding fails the specified copy-robustness check. The six linked events need not be six independent decisions by the maker.

### Follow-up C and D results · pooled windows and realizable rotations

[Window scan](../../results/work/W456/pool.json) gave native p=.432 raw and .374 with first representatives. Width 6 gave .389 and .528, width 7 gave .061 and .224. At m=8 native H was 12 versus mean 14.54 raw, 7 versus 9.42 for first representatives. Under the conditional phase weighting, simultaneous upper limits at m=8 were 1.723 and 1.931. The maximum over standardized windows had only .023 and .482 power at fourfold weight. The raw maximum test can lose power as the weight increases because the phases maximizing the long-window count do not clear the menu threshold dominated by short-window peaks. Exact single-window limits use that window's own count. Direct phase replay and block convolution agreed. The phase scan is underpowered by its declared rule.

[Realizable rotations](../../results/work/W456/orbit.json) retained 47,43,51,39,84,68,57,59,54 origins per panel when matching suffix counts. Matching full counts too retained 31,1,39,27,53,27,37,5,3. W1 therefore stayed fixed in the latter control. The first list yields 4,169,749,089,725,856 tuples, the second 25,925,233,815. The seven crossing-count thresholds for reaching the observed peak are 1,3,6,4,5,5,4. Convolution drops a tuple from the complement as soon as any of these is reached.

| Preserved spectrum | Exact native maximum p | Simulated p | Exact H≥12 p | Width 6 / 7 maxima, simulated p |
|---|---:|---:|---:|---:|
|Suffix|.63065|.63055|.78633|.07016 / .01604|
|Suffix and full|.67868|.67866|.80091|.08871 / .00686|

The unadjusted joint lag-3 tails are .00337 and .00212. Both references rotate members of the linked family independently across panels. B explains why small recast tails under such references are insufficient.

### Follow-up E and F results · schedules with the same lag profile

A first-hit schedule has one outgoing edge at most per start and one incoming edge at most per end. Its components are increasing chains. Every schedule of this form is realizable. At a root choose a label absent from the previous eight suffix cells, respecting the join. At a nonroot copy its predecessor. An intervening repeat of the predecessor would require an earlier outgoing edge from that same start or an illegal fresh draw. Thus the intended hits are exactly the observed short first returns in a rendered word.

For each start the dynamic program either skips it or reserves a free endpoint two to eight places ahead and advances that lag's quota. A bit mask drops reservations once no future start can reach them. An integer polynomial records the number of schedules by H. Multiplication across panels gives the exact null and reweighting coefficients by q to the power H gives power. At fixed q>1 larger H always has larger likelihood ratio. The initial counter matched 160 small exhaustive cases.

Under [independent feasible schedules](../../results/work/W456/exact.json) the null mean is 13.155, with **p=.70061** for 12 or more. The 5% rule needs 19. The one-sided 95% upper limit is q=1.587. It depends on treating copied paths as independently placeable between panels.

| q | Exact mean H | Simulated mean H | Both references pass /256 | Original rule /256 | Pooled rule /256 | Exact pooled power | Exact power holding copies fixed |
|---:|---:|---:|---:|---:|---:|---:|---:|
|1|13.155|13.031|11|9|9|0.0430|0.0196|
|1.5|17.244|17.145|41|37|80|0.3462|0.1108|
|2|20.523|20.328|70|64|181|0.7187|0.2722|
|3|25.565|25.375|163|158|251|0.9770|0.6124|
|4|29.351|29.254|215|210|255|0.9988|0.8240|
|8|38.692|38.422|253|252|256|1.0000|0.9939|

The two three-weight batches used 1728.37 summed elapsed seconds across six runs. Check and protected counts took 124.56 and 33.10 s. The [simulation checks](../../results/work/W456/check.json) give 95% Wilson intervals for each rate. The primary false-call rate was 3.52% (1.86–6.55%) and detection at q=4 was 82.03% (76.87–86.25%), passing both criteria. At q=2 the original decision detected only 25%. All six mean H values agreed with the exact means within 1.19 standard errors. Direct replay covered every generated peak, advantage and crossing total and both reference tails for the first case at each weight. The case files cases0.json through cases5.json follow the table's order.

The independent replay initially multiplied the score variance by an extra N. The first comparison failed. Removing that factor in check.py restored the specified hypergeometric variance. No production calculation or control was changed.

Under [fixed passages](../../results/work/W456/protect.json), the prefix and atlas initially cover 579 positions, rising to 589 after chain closure. Free hits per panel are 5,0,1,9,5,8,2,0,2. Of 32 free hits, **7 crossed against 5.453 expected, p=.27928**. The rule needs 10 and the q upper limit rises to 3.649. At lags 2–5 the native tail was .394 versus .678 at width 6. At lags 2–6 it was .292 versus .127 at width 7. These are descriptive. Neither pooled native test corroborates a seam preference.

All panels have at least 20 ranks unused at protected positions, so new chains can avoid every protected rank plus the previous eight cells. One globally missing label can be placed at the first of 406 free roots, preserving full coverage. The endpoint counter independently recovered all nine original panel polynomials. Forward and reversed protected counts agreed for each panel and layout, with 96 additional small exhaustive tests. Conditioning fixes equality inside the registered intervals but permits changes to other similarities and to label histograms.

### Follow-up G results · known online law

At a given step let b count recent nonadjacent candidate labels still in memory after reset, and a count additional candidates in continuous memory. Under the reset law the latter set has mass p=a/[82−(1−r)b]. Continuous memory downweights just this set by r before normalization. The one-step affinity (sum of square roots of paired probabilities) is (1−p+p√r)/√(1−p+pr). The calculation minimizes over counts allowed by the two history lengths, including unreachable combinations for safety. Recursing over the shared history gives a product lower bound A on packet affinity.

Grouping outcomes by rejection can only increase affinity by Cauchy–Schwarz. For size ≤.05, power is at most (√.05 A + √.95 √(1−A²))² when A>√.05, otherwise at most one. For r=0 the continuous support lies inside the reset support. On it every continuous memory window has distinct labels, so the reset/stream likelihood ratio c is constant, the product of available continuous choices divided by available reset choices. Rejecting outside that support and randomizing at size .05 inside gives exact power 1−.95c. Exhaustive short words checked this calculation.

The [oracle](../../results/work/W456/oracle.json) took 100.23 s. The first packet of each holdout arm at each weight was rescored by explicit label probabilities for the whole packet. Each of the four calibrations used 1,999 packets. The held-out columns give calls per 2,048 and reset rates with 95% Wilson intervals conditional on calibration. The simulated detector is calibrated by sample ranks. The proven bounds refer to true size .05.

| Weight r, memory 8 | Stream calls | Reset calls | Reset rate (95%) | Affinity ceiling | Refined ceiling |
|---:|---:|---:|---:|---:|---:|
|0.25|114|1950|0.952 (0.942–0.961)|0.9998|0.9628|
|0.5|90|1264|0.617 (0.596–0.638)|0.8176|0.6685|
|0.75|92|490|0.239 (0.221–0.258)|0.3774|0.2479|
|0.9|98|195|0.095 (0.083–0.109)|0.1472|0.1017|

The [refinement](../../results/work/W456/envelope.json) took 12.70 s. Let T be the continuous history length and K the retained length including the immediate predecessor, even at a seam. The largest released mass pₘₐₓ is (T−K)/[82−(1−r)(K−1)], attained for distinct labels. When the histories differ the reset/stream ratio under stream has conditional mean one and lies between L=1−(1−r)pₘₐₓ and U=1/r. A convex function lies below its chord on that interval. Replacing the ratio by U with probability (1−L)/(U−L) and L otherwise therefore increases or preserves expected convex loss. Applying this backwards to the product works because the endpoints depend only on coordinates and multiplication by any fixed nonnegative value preserves convexity.

Convolving independent high-factor counts under each law gives the mass and first moment in each count group. For k highs the extreme products use U to power k and the smallest or largest remaining low factors by value. Applying the chord again gives a finite distribution that gives an upper bound. Selecting its largest ratios first up to stream mass 1/20 bounds any size-.05 test, since for any threshold t≥0 power is at most .05t plus the stream expectation of the positive part of the ratio minus t. The program uses exact fractions and checked 32 exhaustive small examples. Independent replay (about 2 s) derived all 35 affinity calculations from distinct histories on physical rows, recovered the hard-rule ratios, and reproduced all 28 soft bounds within 1e−10 by minimizing that threshold expression.

For half weight the eight-cell ceiling is **.6685191 rounded upward**. All tested memories at r=.5, .75 or .9 and memories 2–5 at r=.25 have proven ceilings below .75. Even hard memory 2 has exact randomized power only .5394 here. These are sample-size limits for the specified online laws. They are separate from E's imposed crossing weights and the hard full-coverage plants.

## Limits

The full grid necessarily lacks within-line comparisons at lags 6–8 for width 6 and 7–8 for width 7. On supported lags the native effect fails both null thresholds and both recast comparisons. Artificial widths were specified in advance, but the joint-hit menu was prompted by their results and does not provide an independent discovery. Rotations, weighted schedules and online generators represent different assumptions about dependence, available labels and the meaning of suppression. Their probabilities cannot be pooled. None establishes a stream anchor, an alternative physical layout or a decoding rule. Only equality paths were examined. No plaintext was generated or selected, no key fitted and no recovery gate attempted.

## Next

No further within-item run is warranted. The primary contrast, realizable rotations, dependence on copied passages, graded effects and bounds on power under the stated soft rule are covered. More samples cannot supply the five missing exposure classes. Resolving those would require changing the recasts or the lag range, and testing the exploratory recast coincidence independently would require new material.

WORK_SUMMARY id=W456 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=29
