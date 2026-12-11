# W470 — Check for seven strictly alternating two-sign pairs (Codex worker, GPT-6, 2026-12-11T23:40:31Z–2026-12-11T23:58:23Z UTC)

## Result

Neither development pair alternated through E4. The maximum supported matching on the nine suffixes is **zero**, against seven required.
The panel counts allow at most four supported alternating pairs under any ordering, and the exact shuffle probability of zero is 99.85%.
All 24 deliberately well-exposed alternating controls recovered their seven pairs. Random exposure was much less reliable.
Dropping the exposure requirement allows nine disjoint pairs, including rare signs. These data exclude the specified well-exposed convention but leave weaker homophone rules open.

## Test as fixed before running

Registered 2026-12-11 23:41:22 UTC. F2335-5 in [Gather 2335](../gather/GATHER_2335.md) motivates seven two-sign classes. Strict ABAB is a strong reading of “may be used alternately”. I2335-3/4 motivate partner tests but neither similar neighbours nor a ban on adjacent partners is necessary here. [W367](WORK_W367.md) measured synthetic timing and IDEAS I2136-2 concerns copy transfer. The [78-pool certificate](../HOMOPHONES.md#plaintext-independent-cyclic-pool-lower-bound) and research-map entry of October 6 already exclude 76 fixed cyclic classes across eight whole bodies. Cutting off openings can remove violations. The new comparison uses all nine suffixes, explicit support and a panel split. The published panels are reused, with no claim of fresh data.

Cross-check data/derived/messages.json and trigrams.csv using scripts/corpus.py conventions. Drop raw cell 0, keep glyph 66 as body clock 0, protect [0,24), score [24,end). Use ascending body glyph values. Scan all 3,403 unordered pairs, with independent phase per body. Every noninitial retained event forecasts the opposite of the previous retained sign, even if a body contains only one distinct member. Empty and length-one sequences give no forecast. Development (E1,W1,E2,W2,E3,W3) needs both counts >=2 together in >=2 bodies and zero errors in all six. Test every surviving edge on E4,W4,E5. Require both present together in >=2 bodies, >=8 total forecasts and zero errors in all three. Compute maximum matching at both stages and also report exposure alone and strict compatibility without thresholds. Check projections independently by intervening positions and matchings by an independent exact algorithm.

One primary statistic, final matching size. Repeat all selection in 399 independent per-body uniform suffix multiset permutations, rejecting adjacent doubles including the seam. Use (1 + number >= observed)/400. Require >=7 disjoint supported edges, p <= .05 and >=18/24 positive recoveries (all seven true edges in supported graph and matching size >=7). A smaller exact maximum closes the supported convention only. Calibration or replay failure makes affected inference UNCLEAR.

For 24 paired controls, randomly partition 82 nonlead labels into seven disjoint pairs and remaining singles, with 66 also single. On one 76-token tape per packet keep 66 first, fill remaining opening uniformly without adjacent repeats. Place four of each designated token in every suffix (nine held forecasts per pair), fill remaining slots with uniform singletons, uniformly shuffle rejecting adjacent token repeats including seams. Expand designated occurrences including openings with random per-body starting phases then alternate, or use independent fair choices on the same positions. Require full body inventory in both, redraw whole packet if needed. Opportunities mean pooled positions, not realized sign counts. Seed Python Random by big-endian SHA256 of W470|arm|case (zero-based arm null or control). No key recovery or language selection.

### Follow-up A — Is there room in the histograms? Fixed 2026-12-11 23:44:10 UTC

After seeing the primary zero and unthresholded nine, separate count and order. Within each panel a pair needs absolute count difference <=1. Compute exact matching bounds on these necessary edges with and without support, separately for development, held and joint. Inspect all 84 choices of three held panels, keeping the support rule, and count the greatest achievable minimum total number of forecasts over seven disjoint strict pairs, irrespective of split. Also measure the corresponding bottleneck in number of panels containing both, number with both twice, and total uses of the less frequent member. These are deterministic sensitivity checks with no selection credit. Scan common starting clocks 0..24 for the first point admitting seven unthresholded pairs. Reuse earlier pair_witness and independently enumerate matchings on the sparse strict graph. A count ceiling <7 precludes a positive of the supported form under any within-panel ordering. No inference that seven classes never existed follows from insufficient exposure.

### Follow-up B — Matched exposure controls, fixed 2026-12-11 23:44:10 UTC

With four pooled uses every suffix, fair draws may fail support before ordering is tested. For each of the 24 positive tapes use independent uniform permutations of each designated pair's suffix signs within each panel (Random as above, arm balanced), leaving pooled positions, individual counts, opening and all other signs intact. Apply identical screen. Additionally test 24 sparse controls (arm sparse), same tape construction but each designated token independently chooses two development panels with four uses and zero in others, and a random permutation of 4,4,3 held uses. Compare alternation with the same balanced counterfactual. This places each true edge exactly at both thresholds. Require >=18/24 recoveries and <=1/24 balanced matching sizes >=7 per design. Report planted-edge survival separately. Check graph solver on all 32,768 six-vertex graphs by independent recursion.

### Follow-up C — How close are seven pairs? Fixed 2026-12-11 23:45:29 UTC

A showed the primary shuffle can never attain seven. Two descriptive secondary contrasts use the same 399 null packets plus 399 new within-panel permutations of consecutive eight-cell suffix blocks (last short block included as a movable unit, reject seam doubles, seed arm block). These preserve within-block ordering and counts. (1) Maximize the weakest edge's total forecasts across seven disjoint strict pairs without support, score -1 if impossible. (2) Minimize total wrong next-sign forecasts over exactly seven disjoint jointly exposed pairs, ignoring the strict filter. Each error is one local break of the alternation rule. Compute the order-free lower bound using max(0, absolute imbalance minus one) per body. Reoptimize all choices on each null. Check the Eye optimum by independent exhaustive enumeration, and the number of breaks by direct stream traversal. Report the minimum possible worst-edge breaks as a deterministic diagnostic. Use inclusive plus-one upper/lower tails respectively, Holm across four comparisons, require both null types for an anomaly. Post-selection exploratory evidence only, no primary rescue.

### Follow-up D — Phase dependence of the weak seven, fixed 2026-12-11 23:46:46 UTC

The unthresholded suffix matching leaves nine possible pairs including rare ones. Ask whether seven remain under either of two stricter rules on those same suffixes. First require a common starting sign per pair at each reset. Second let phase continue without consuming the removed openings, concatenating the nine suffixes. Check natural order and allow any common order, also allowing independent reversals of whole panels shared by all pairs. These are deterministic ceilings with no support requirement, no statistical credit. For continuous use the total counts must differ by at most one. For reset the first sign must agree in all nonempty projections. Use exact matching upper bounds and explicit witnesses, including at the most permissive orientation. Independently check any ceiling below seven or give a counterexample to exclusion. Positive controls must realize seven under the corresponding phase convention.

### Follow-up E — Exact null and attainable ceiling, fixed 2026-12-11 23:48:07 UTC

The 51 supported opportunities leave just six count-compatible edges. Compute the exact null law of the primary matching size, including zero and the upper endpoint. For every subset of the six, count simultaneous alternations in each panel using valid internal orders of linked labels and inclusion-exclusion on adjacency of all other labels, including the fixed opening seam. Multiply independent panel probabilities then invert subset sums to recover probabilities of each exact surviving graph. Validate on exhaustive small multiset permutations with overlapping and disjoint edges, and check normalization and nonnegativity. Construct a synthetic rearrangement with unchanged histograms and openings for a maximum balanced matching, verifying no doubles and both implementations of the screen. Independently cross-check phase controls on odd-length projections, since the four-use positive tapes do not distinguish continuing from restarting. This is a calibration and feasibility certificate, no new statistical contrast.

### Follow-up F — Frequency and unconditional sensitivity, fixed 2026-12-11 23:49:20 UTC

F2335-5 names frequent classes. Without mandating support, enumerate all seven-edge strict matchings on the fixed suffixes and pool each pair into one token. Compute the best possible rank of the least frequent paired token among 76 types (one plus number strictly more frequent, ties favourable), and largest attainable minimum total pooled count. Report whether all seven can be top seven. Also check how many such matchings permit no adjacent equal pooled tokens, a restriction of the control generator only. Cross-check rank feasibility by thresholding edge sums and counting above-threshold singleton removals. No plaintext mapping.

Control power conditional on planted exposure is mechanistic. Measure how often that exposure actually arises in a simple random tape. For weights 1 through 6 per designated token against unit singles, draw 399 paired packets per weight, seed arm rate-W (W the decimal weight), case zero-based. Use primary construction with all positions after lead sampled sequentially proportional to weight except the previous token. Redraw if either inventory incomplete. Count packets with all seven true edges retained, and separately all seven tokens at least tied for seventh. Check projected results against token counts and direct graph replays on the first and last packet of each weight. Descriptive power curve only, no calibration change or statistical test. This addresses weakness of the positive design, which forced abundant opportunity.

### Follow-up G — Can a frequent-class test actually detect the weaker plants? Fixed 2026-12-11 23:50:50 UTC

F revealed weak unconditional power and an Eye best rank of 26. Freeze a secondary diagnostic that searches all strict pairs without exposure and minimizes worst pooled rank, sentinel 77 if seven impossible. Repeat on the same 399 single-cell and 399 block shuffles, inclusive lower tails. Use Holm over these two and C's four contrasts together. No primary revision. On 399 fresh weight-three paired tapes (arm sensitivity, law F), check top-seven feasibility and unique recovery by enumerating every strict matching with pooled worst rank <=7. Count tests on both arms, including ambiguous passes. Require >=75% unique correct recoveries and <=5% fair passes for useful conditional discrimination on this specific synthetic law. Independently validate the optimizer against explicit reduction to 76-token counts. This check is motivated by F and cannot establish historical intent.

## What was run

From repository root, `python3 -B scripts/work/W470/<name>.py` for each row in order. Python 3.9.6 standard library, one process per script. Same-stem JSON receipts in [results/work/W470](../../results/work/W470/). Times below are elapsed seconds measured inside each run. Shared matching routines are in `scripts/work/W470/matching.py`.

| Script | Scope | Seconds |
|---|---|---:|
| screen | Eye, 399 shuffles, 24 paired controls | 71.52 |
| bounds | 84 splits, 25 cuts, four bottlenecks | 5.82 |
| controls | 32,768 graphs and two sets of 24 paired packets | 20.83 |
| distance | 103,057 seven-matchings, 798 nulls | 38.72 |
| phase | 512 direction choices, arbitrary-order feasibility | 9.27 |
| exact | 64 edge subsets, 1,458 small cases, four-pair witness | 5.11 |
| frequency | 1,657 matchings, 2,394 paired packets | 15.55 initial, 16.01 replay |
| rankcheck | 798 nulls and 399 fresh paired controls | 82.83 |
| replay | independent enumeration on the same 399 pairs of packets | 75.58 |

I used the installed python3 because python was absent. The bounds script initially stopped on the empty projection in a support check. Checking that two labels exist before taking a minimum fixed it. The rule stayed fixed. All inputs are published. I used the two derived carriers and recomputed triangles from JSON rows with `scripts/corpus.py`, without invoking its file-writing main function. Body lengths are 98,102,117,101,136,123,118,119,113. The scan covers 811 suffix cells. Body values are 0 through 82, so numeric glyphs and ascending ranks agree.

## Results

### Primary graph and forecasts

Each entry gives edges / maximum disjoint pairs. The held column in isolation describes all pairs, before intersecting with development.

| Filter | Development | Held alone | Joint |
|---|---:|---:|---:|
| Exposure only | 410 / 24 | 232 / 11 | 51 / 10 |
| Exposure and per-panel count balance | 70 / 21 | 49 / 10 | 6 / 4 |
| Strict order ignoring exposure | 133 / 16 | 441 / 35 | 33 / 9 |
| Strict order with exposure | **2 / 2** | 3 / 2 | **0 / 0** |

Both selected projections are shown in full. A is the smaller number and B the larger, dash means empty. A forecast is made only after seeing the first member in a panel.

| Pair | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Held correct |
|---|---|---|---|---|---|---|---|---|---|---:|
| 8,60 | B | – | BAB | ABAB | BABA | A | BBBB | AB | BABA | 4/7 |
| 18,79 | B | BA | A | A | BABA | ABAB | ABBBAB | AB | AB | 5/7 |

Both have both members in at least two held panels. Each fails the eight-forecast rule and independently breaks alternation on E4. I checked every selected sequence. No plaintext was produced.

The 399 null development matching sizes 0 through 6 occurred 41,125,128,80,21,3,1 times respectively. All 399 joint sizes were zero, giving inclusive **p = 1**. The alternating controls recovered all seven planted edges in the selected maximum in **24/24** cases. Every fair arm scored zero, with 122/168 true edges meeting exposure alone. The fixed positive check passes. The Eye matching fails both primary criteria.

### Replay and Follow-ups A–B

For every repeated occurrence, the open gap back to its previous occurrence must contain its partner. Checking that in both directions is equivalent to strict alternation. Literal projection checks agree for every development-eligible edge in every main packet and all Eye pairs. I also reused `scripts/cyclic_pool_pair_bound.py`'s pair_witness on the nine suffixes. The matching routine contracts odd cycles and returns vertex-disjoint edges. For each certificate remove the listed cut vertices. Any matching uses at most one edge per removed vertex plus the sum of floor(component size / 2) over remaining components. The witness attains that bound. Independent vertex subset recursion agrees on the primary graphs and all 32,768 simple graphs on six vertices.

The six jointly exposed, count-compatible pairs are (5,40), (5,42), (5,54), (21,30), (31,63), (40,42). The first, second, third and last use just four labels, so at most two of those four edges can coexist. Together with the other two this caps the matching at four. The [exact receipt](../../results/work/W470/exact.json) provides a same-histogram, same-opening, no-double rearrangement attaining four. **Seven is impossible even with arbitrary reordering** under the fixed exposure rule.

Across all 84 splits, exposure alone allows seven in 60. Count balance plus exposure never allows more than four, and strict support gives zero edges throughout. Without support, the maximum first reaches seven after dropping 19 cells per body, then eight at 21 and nine at 24. At 24 a nine-pair witness is (0,35), (1,56), (3,65), (15,33), (18,69), (24,28), (27,76), (29,82), (53,70). Among all strict seven-matchings, separately maximizing the minimum over their edges gives five total forecasts, three panels with both present, zero panels with both twice and six occurrences of the less frequent member. Thus at least one pair in every such seven has at most five forecasts across **all nine** panels.

With all individual counts held fixed, the balanced negative controls retained 0/168 planted edges in each design. Dense negatives had maximum zero throughout. One sparse negative had one incidental edge. Threshold-level positives selected all seven in 24/24. These controls distinguish the ordering requirement at adequate exposure.

### Follow-up C

The best seven jointly exposed pairs still make **42 errors** (125 forecasts in one optimum). Its pairs are (40,42), (60,78), (34,72), (30,79), (21,67), (25,73), (31,63). Count imbalance alone forces at least three errors when optimized separately. The smallest possible worst error count on any of seven edges is seven. Vertex branching and exhaustive enumeration of all 103,057 matchings agreed on both sum minima. Each equal neighbour in a projection costs one local phase break. This need not equal the number of substituted signs.

| Secondary measure | Eye | Cell shuffle median, p | Block shuffle median, p |
|---|---:|---:|---:|
| Weakest total forecast count in best strict seven | 5 | 4, .450 | 4, .440 |
| Minimum total breaks for seven exposed pairs | 42 | 40, .800 | 40, .755 |

All four Holm-adjusted values were 1. No evidence of near-alternation by these measures.

### Follow-up D

Ignoring exposure, a fixed starting sign for each pair at every reset permits zero pairs forward and at most two with any shared panel reversals. Continuous alternation across concatenated suffixes gives these exact maxima.

| Panel sequence | Forward | Arbitrary whole-panel reversals |
|---|---:|---:|
| Natural | 0 | 2 |
| Any common ordering | 4 | 5 |

Only 15 strict edges have total counts within one. Their matching size is six, already ruling out continuous seven. For the sharper bounds I tried disjoint candidates from largest down, recording which panel subsets and last signs allow a continuation. A second implementation propagates possible initial phases using prefix parity instead. Both agreed. The five-pair witness uses W1 reversed, E1 reversed, E3, W2, E5, E2 reversed, W3 reversed, W4, E4, with (0,15), (1,56), (3,24), (28,29), (53,76). All 24 dense and 24 sparse controls retained all seven under their respective constructed phase rules. An odd three-event example separates restart from continuation. These bounds assume the removed openings consume no phase.

### Follow-up E

I counted the primary null exactly. For each of 64 subsets of the six possible edges, I counted allowed internal strings in each connected group using remaining multiplicities and the last endpoint of every incident pair. Internal doubles would violate an edge. For each unrelated label of multiplicity n, glue selected consecutive copies together, leaving b units with signed coefficient (-1)^(n-b) times binomial(n-1,b-1). Interleave the group strings and these chains in order, subtracting interleavings starting with the opening's last sign. This inclusion-exclusion leaves precisely the desired no-double arrangements. Multiply counts across panels. Subtract strict supersets by Boolean inversion to get each surviving graph's exact mass. All masses were nonnegative, summed to the total and the panel counter passed 1,458 exhaustive small comparisons.

| Matching size | Exact-null probability, rounded |
|---:|---:|
| 0 | .998492319 |
| 1 | .001507403 |
| 2 | 2.77845e-7 |
| 3 | 6.84101e-12 |
| 4 | 2.95091e-17 |
| 5 or more | 0 |

Zero is expected. The exclusion rests on exact incompatibility with the specified prediction, without evidence for unusual avoidance.

### Follow-ups F–G

There are 1,657 ways to choose seven strict pairs ignoring exposure. Of these 111 also permit the control tape's no-adjacent-equal token condition. Even allowing adjacent tokens, the largest possible minimum pooled frequency is 12. The least frequent pair ranks **26th at best** among the 76 collapsed types with ties favourable. For example (0,35), (1,56), (3,65), (15,33), (18,69), (24,70), (53,76) give 13,16,16,12,19,15,13 uses. Thresholding possible pooled counts and tracking higher-frequency singleton removals independently confirmed the optimum. The historical description does not specify a numerical rank.

| Relative token weight | True seven all top seven | True seven all supported | Both |
|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 |
| 2 | 64 | 0 | 0 |
| 3 | 350 | 0 | 0 |
| 4 | 398 | 3 | 3 |
| 5 | 399 | 49 | 49 |
| 6 | 399 | 148 | 148 |

Each row uses 399 complete packets with random exposure. No true fair edge survived. After extracting a shared generator for G, the F rerun reproduced all fields except elapsed time. The primary exposure requirements can easily miss real alternation even on frequent tokens. The separate top-seven constraint also fails directly on the Eye suffixes.

G's best-rank lower tails are .675 for cell shuffles and .745 for block shuffles. All six C/G Holm-adjusted values are 1. In the 399 fresh weight-three controls, 385 alternating packets and zero fair packets admitted at least one top-seven solution. The true set qualified in 352. Of 385 passes, 335 were ambiguous, 44 uniquely correct and six uniquely wrong. **44/399** unique correct recoveries miss the 75% criterion. Frequency can mark a difference between the two artificial arms while leaving the membership ambiguous.

The direct G run was interrupted during synthetic enumeration because the first filter left 22,084,579 candidate sets for full tape reconstruction. It received no credit. The completed run uses the same tapes and rank definition, enumerating by minimum pooled count t. Replacing two singleton counts by their sum changes the number above t by the indicator for the sum minus both singleton indicators. The recursion counts each matching exactly once by requiring at least one sum equal to t. The separate replay enumerates by descending pooled counts, reconstructing the collapsed tape at accepted leaves. Its first attempt failed an assertion because the partial upper limit allowed unmatched high signs to pair even at a leaf. It now charges each remaining high singleton at the leaf. The replay case arrays list alternating solution count, true-set inclusion, fair solution count and true-set inclusion in that order.

Both completed implementations agreed on every field of all 399 paired cases. The nine JSON receipts total 136,950 bytes, largest 54,973 bytes.

## Limits

The supported seven-pair prediction fails exactly. The null conditions on the histograms that already rule it out, so the p-value cannot measure how surprising those counts are under a generative cipher. The positive controls demonstrate detection at prescribed exposure. They do not model natural language, the shared opening tree or frequency variation between real messages. Independent panel phases give the proposed rule considerable freedom. Rare pairs, optional alternation, exceptions, different reset points, overlapping pools and other homophone selectors remain unresolved. No fitted key, planted recovery gate or plaintext trial was attempted.

I stopped short of the hour because the specified graph, all panel splits, count ceiling, exact null, weak seven-matchings, phase variants and synthetic sensitivity have been resolved within this scope. More random draws cannot change the feasibility certificate. Inferring a different selector or assigning plaintext names would change the question.

## Next

No further strict-pair run proposed.

WORK_SUMMARY id=W470 verdict=NOTHING readable=no gate=none eye_data=yes minutes=18
