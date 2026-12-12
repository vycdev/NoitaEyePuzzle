# W487 — Test a preceding pupil as a second reading marker (Codex worker, GPT-6, 2026-12-12 02:26:44–03:04:17 UTC)

## Result

All three preceding pupil positions lowered held-out log scores on E4, W4 and E5. The best total was −7.79 nats, ordinary under both nulls.
No order preserving each intact run’s bigrams and endpoints can produce even one positive panel gain at the specified split and smoothing.
That makes the required 18/24 matched detections impossible. We got 0/24, even though 18 packets showed the intended direction on both sides.
This is an underpowered test of contextual reading. It identifies no mark and does not rule out a noisy second reading.

## Test as fixed before running

2026-12-12 02:27:43 UTC. The queue's W487 is a predictive version of I2292-8(b). F2292-33 in notes/gather/GATHER_2292.md describes a sometimes missing dot on the previous sign distinguishing de/do. Targeted searches of notes/IDEAS.md and data/research-map.json for preceding pupil/sign, neutral vs directed, central pupil and second-order/conditional prediction found the proposal but no identical test. W189 documents center=0. Prior all-panel openings, alphabet and atlas are public. This split checks transfer within the published corpus, with no claim of fresh data.

* Cross-check E via corpus.load/triangles and CSV. Remove external raw 0, index body from 66. Subtract [0,24) and both body intervals in each of 18 A rows (results/eye_passage_context_atlas_20261029/ATLAS.json). Take overlapping contiguous triples in each remaining run only. Use natural order E1,W1,E2,W2,E3,W3 for training, E4,W4,E5 for testing. Condition on exact middle rank in ascending full body chart. For each of three canonical digits a,b,c of the first glyph use zero vs nonzero, predicting digit b of the third glyph among 0..4, from glyph values, never rank digits.
* Train p(y|m)=(n_my+1)/(n_m+5), q(y|m,z)=(n_mzy+5p)/(n_mz+5). Add natural log(q/p) separately per held panel. Maximize total over three positions, first in ties. For each null redo the maximum, inclusive upper plus-one tails (1e-10 tie tolerance). Holm .05 over two tails, require both and strictly positive gains on each held panel for the same winning position.
* Shuffle whole first glyphs among triple records within (middle, train/test) 1,999 times. Separately sample 999 independent uniform Euler paths per packet collection, redrawing each intact run with fixed endpoints and directed edge counts by uniform last-exit trees and shuffled other exits. Replay by aggregated count tables and test trail generation against tiny enumeration.
* Primary power on 24 reordered packets retaining these very run graphs. Cycle planted digit a,b,c eight times. Per case assign each rank a random preferred central value 0..4. For each run take the first of 256 Euler draws maximizing agreements between preceding neutrality and preferred outcome indicator. Verify realized association by summed within-middle centered cross-products separately in train and pooled test (positive required in both). No retry, count as detected only if also passing both tails and signs at the planted winner. Repeat full null tests per case. Require ≥18/24 detections for adequate power. SIGNAL needs adequate power and Eye pass, NOTHING for adequate power and miss, UNCLEAR on failed controls. No mark identification from failure. Batch 23 SHA256 W487|arm|case seeds override general queue default. No fitted recovery.

### Follow-up 1 — Is the sign condition reachable?

Fixed 2026-12-12 02:29:25 UTC after the negative scores. For each feature relax the Euler constraint to arbitrary bijections between arrivals and departures at each vertex separately within each run. Include a dummy arrival/departure at its start/end and discard dummy pairs from scoring. Maximize the panel gains and pooled gain separately by summing per-middle maxima, with arbitrary train and test choices. A nonpositive ceiling on even one panel per feature certifies no run-preserving plant can pass. A positive ceiling alone is inconclusive. Replay bounds with another construction. Count exact held trail support by DFS and verify the sampler on small open/closed/parallel-edge examples by comparing 20,000 draws each to exhaustive support (require full support and per-cell error below six binomial SD). Independently recompute the actual gains from the CSV using a separate mask and table logic.

### Follow-up 2 — Pipeline positive and negative controls

Fixed 2026-12-12 02:30:36 UTC. Keep run lengths, split, legal digit chart and no doubles, change edge graphs deliberately. Each synthetic run alternates leaf and hub 82, leaf first. The next leaf has b=1 if the previous leaf's planted digit is zero, else b=0. Draw initial b fairly. For a or c as marker draw its digit fairly 0/1, other non-b non-marker digits uniformly 1/2. For marker b this gives alternation. Scramble into a uniform Euler trail as paired null, then restore the specified outgoing order by per-vertex queues, checking equal edges, endpoints and exact leaf rule. Full primary tests for 24 pairs (arm hub or hub-null, case 0..23, plant generator hub-source), preferred value 1 for association. ≥18 correct positive detections and ≤2/24 null passes support implementation sensitivity under high repetition only. These cannot replace the matched controls.

### Follow-up 3 — Would changing split strength suffice?

Fixed 2026-12-12 02:31:46 UTC. Hold add-one base, masks, split, features and per-run margins fixed. Extend the routing certificate to all common positive split pseudocounts L, without searching for a winning Eye setting. For each token, bound log(q/p) by q/p−1. Divide by t=1/(1+L)>0. Each resulting term (n_zy/p−n_z)/(1+(n_z−1)t) for nonempty rows is monotone, so its maximum on a closed interval is at an endpoint. Zero for empty rows. With exact fractions, bound each term separately, then maximize over relaxed routes per middle and sum. Bisect [0,1] up to depth 14 if necessary. A strict negative bound over the full interval for pooled gain or any one panel per feature closes this entire smoothing rescue. Otherwise report unresolved intervals. Verify independently with the CSV route construction.

### Follow-up 4 — All six/three split capacities

Fixed 2026-12-12 02:32:25 UTC. Repeat the exact sign-capacity test alone on all 84 panel splits × 3 features (same runs, L=5). Include products for each nonempty subset of held panels, each maximized jointly at a middle, allowing disconnected circuits. If any product ceiling ≤1 the all-positive condition is impossible even with hindsight. Otherwise leave UNKNOWN. Cross-check all individual and pooled bounds by the first floating implementation. No picking a new split or testing Eye tails across splits.

### Follow-up 5 — Distributed synthetic dependencies

Fixed 2026-12-12 02:33:05 UTC. The hub graph deliberately concentrates observations. To check whether power survives spreading evidence over 83 glyphs, generate 24 new synthetic packets (digit i mod 3) on the same runs, with two distinct uniform random central outputs per middle, one per preceding status. Sample first two values uniformly without adjacent repeats and then uniform legal successors with the required central value excluding the current value. Use arm distributed-source, draw rank pairs in ascending order, then runs in natural order. As with the hub, scramble outgoing orders with uniform trails then restore the planted queues, verifying every triple and graph. Run full screen and matched scrambled negative control (distributed and distributed-null). Same ≥18 detections, ≤2 null passes criterion. Record how many test triples have both classes observed in training. This checks a high-contrast effect under sparse ranks, with synthetic edge counts. It cannot change the primary verdict.

### Follow-up 6 — Can a paired prediction test qualify instead?

Fixed 2026-12-12 02:34:29 UTC. The sign obstruction motivates a different, secondary qualification test. Keep the primary p,q and intact triples but leave each panel out in turn. At each held (panel,middle) subtract the mean log gain across every permutation of the preceding glyph within that group. Thus singletons and groups with a constant response or marker contribute zero. Sum residuals over all nine panels, maximize across the same three features. Compare against 1,999 fresh within-(panel,middle) permutations and 999 run-wise Euler packets, repeating all folds and selections. Same Holm rule. The Euler reference distribution is common to the 24 primary plants and Eye, so use common draws from the fixed graphs. Use paired-perm|case and paired-euler|shared after W487 prefix. Check the centering by direct prediction and permutation expectation. Require the planted feature winning, both tails and primary realized association on ≥18/24 primary cases before computing any secondary Eye result. If it qualifies, also require ≤2 passes on 24 fresh graph-null packets and apply .025 familywise to an exploratory Eye comparison (Holm within this half-budget). Failure stops this extension. No transfer of credit to the main test.

### Follow-up 7 — Missed marks at fixed one-glyph counts

Fixed 2026-12-12 02:35:54 UTC. F2292-33 explicitly allows inconsistent marking. Keep each run's multiset, endpoints and no doubles, free the directed edges during synthetic construction. Across 24 common random charts (arm omissions-chart), draw two distinct preferred center digits per rank as in Follow-up 5. Generate arms with 0%, 25%, 50%, 100% missed neutral marks. For each interior slot draw a uniform remaining nonrepeating token, restricted to preferred center if available given the preceding pair. The first such slot is unrestricted. A missed neutral uses the directed preference. Force last endpoint, retry whole run on a dead end, at most 1,000 attempts, a cap is UNKNOWN. Arm omissions-P-source and case i, P integer percent. As before, scramble each packet via its own run graphs and restore by reordering exits. Audit the realized preference match, association, and full primary detections per arm (arm omissions-P). This gives a finite sensitivity curve, not a population threshold. Require ≥18/24 correct realized detections for any arm called sensitive and ≤2/24 passes on the no-distinction arm. Do not select or rescore Eye settings.

### Follow-up 8 — Exact path support and irreducible errors

Fixed 2026-12-12 02:37:04 UTC. Count distinct orders per graph via directed last-exit determinants, with an independent DFS for runs of tractable support (≤10,000 paths, use residual connectivity pruning). Measure where variability can actually enter the prediction. For each feature count possible local (binary marker, target) tables at held-relevant middles in training, using routing enumeration with a connectivity test, and compare upper bounds on distinct score inputs to raw graph support. In addition, the deterministic distributed plant makes a stronger prediction than W487. Count minimum pooled token exceptions to arbitrary deterministic y=f(m,z) for each fixed digit, and even with oracle binary labels per triple (two most frequent targets per middle). Replay with exhaustive enumeration of output pairs, check zero exceptions on each true distributed plant feature. This is a deterministic constraint check only. No new Eye tail, classifier selection, or interpretation of the best assignment.

### Follow-up 9 — Resolve the primary Euler tail by counting

Fixed 2026-12-12 02:38:41 UTC. Keep the primary maximum, threshold and ≥ tie convention. Try to replace Monte Carlo uncertainty in the check with exact counts of paths at or above the observed maximum. Only local tables at variable vertices relevant to held scoring can change it. For each run enumerate their joint possibilities with multiplicities. Contract specified vertex pairings in the edge-labelled circuit closed through an extra vertex, count completions by a reduced Laplacian determinant and factorials, divide by the original parallel-edge factorials. Check masses against Follow-up 8 and small-run direct enumeration. Combine independent run counts, bounding or aggregating as needed. Verify any close thresholds with rational probability products, replay any conclusion against the simulations. If full three-way combination is not tractable in 25 minutes, report only proved intervals or marginal checks and mark the exact maximum tail UNKNOWN. This checks the same null and cannot override the power result.

### Follow-up 10 — Investigate the distributed negative controls

Fixed 2026-12-12 02:41:33 UTC. Five of 24 distributed scrambled controls passed and all 24 had shuffle p≤.025. Retain the failed control. Audit independently on ten fresh blank packets per distributed graph (240 cases, 10 rounds of i=0..23), using random last-exit pointers with cycle popping instead of the original walk for the blanks. Check every graph and endpoint. Use arms audit-blank and audit for generation and full standard two-null test, case 24*round+i. The uniform Euler null alone bounds joint false passes at .05 under exact randomization, independently per packet conditional on graphs. For this single diagnostic contrast flag excess at ≥19/240 joint passes (one-sided exact Binomial(240,.05) .05 threshold). Separately report shuffle-only and Euler-only counts and check the alternative sampler against small exhaustive supports. This cannot erase the original five passes or promote a signal.

Independent replay for Follow-up 9, fixed 2026-12-12 02:42:55 UTC. Use the same projected multiplicities but reconstruct records from CSV, hold W3's state fixed at each combination, connect the remaining factors by shared (digit,middle), and recombine exact likelihood products by weighted direct threshold comparisons. Require the exact same numerator and denominator. Also measure equality mass to distinguish the inclusive tail from a strict one.

### Follow-up 11 — Isolate scoring calibration on fresh synthetic packets

Fixed 2026-12-12 02:46:21 UTC. The histogram-matched zero-omission arm picked the right digit every time but passed only once. To separate the use of the mark from the change in overall smoothing, compare q to its **own marginal prediction** r(y|m) = Σ_z (n_mz/n_m) q(y|m,z), or p for an unseen middle. This is a valid predictive distribution without knowledge of the test mark. On 48 new synthetic charts (Follow-up 7 generator, indices 24–71) use both 0% and 100% omissions. Compare original and marginal scores with common randomizations, each with its own maximum across all three features and unchanged signs, Holm and realized-direction check. Arms marginal-P-shuffle and marginal-P-trail, case i. Define qualification for the marginal comparator as ≥36/48 intended detections on zero omissions and ≤4/48 passes on 100% omissions. Report the primary comparator descriptively. Verify both scores independently and decompose the true-feature panel gain into log(q/r) plus log(r/p). This tests a scoring change on synthetic data only. Do not apply it to the Eyes.

### Follow-up 12 — How close were the matched plants to their optimum?

Fixed 2026-12-12 02:49:16 UTC. Bound the exact number of agreements attainable for each of the 24 primary binary rules without changing a single run graph. At each vertex enumerate tables pairing incoming neutrality and outgoing preferred-target status with distinct missing-neighbor states. Split the vertex by arrival and departure type, joining those subvertices by the table's entries. Retain the original external arcs. Require connected support after closing through a sentinel. Then a single Euler circuit exists because the expanded graph is balanced, and removing the sentinel gives a legal witness. Optimize the sum directly using local upper bounds. Verify each optimum by reconstructing its path and recounting, compare small supports by direct enumeration and report any gap from the 256 draws. Measure agreement only, with no reinterpretation of the prespecified association check. The sign certificate covers all such plants.

## What was run

Python 3.9.6 standard library, one thread per process. From the repository root run `python3 -B scripts/work/W487/NAME.py` for each name below in order. Create `generated/work_W487/` and `results/work/W487/` first. Only the projected state table goes under generated. Its byte size and SHA-256 are in projection.json. I removed that intermediate after verification. Regenerate it with project.py before combine.py or recount.py. All other receipt names below are in results/work/W487/. Times are elapsed seconds including overlapping jobs.

| NAME | Receipt | Seconds | Work |
|---|---|---:|---|
| screen | primary.json | 150.71 | Eye and 24 matched plants |
| bounds, exact | same stems | 5.16, 0.09 | Routing bounds, DFS, sampler, independent rational replay |
| hub | hub.json | 201.22 | 24 strong pairs |
| strength, splits | same stems | 0.20, 9.42 | Continuous strength and all split bounds |
| distributed | distributed.json | 258.03 | 24 distributed pairs |
| paired | paired.json | 72.92 | 24 paired tests, shared trail bank |
| omissions | omissions.json | 527.02 | 96 histogram-matched packets |
| support | support.json | 2.48 | Exact paths, projections, error floors |
| project, combine | projection.json, euler.json | 31.88, 4.96 | Joint tables, exact inclusive maximum tail |
| recount | recount.json | 78.25 | Independent count from projected tables |
| calibration | calibration.json | 1316.18 | 240 fresh blanks |
| marginal | marginal.json | 509.43 | 48 new paired synthetic charts |
| optimal | optimal.json | 1.57 | 24 × 19 graph-constrained optima |

The batch-specific hash seeds use the digest as a big-endian integer in random.Random. Primary case is eye then integers 0–23. Plant draws use plant, in chart order then run order. Null arms append -shuffle or -trail to main, hub, hub-null, distributed, distributed-null, omissions-P or audit. The 1,999 shuffles permute first-glyph lists in place in ascending middle order, training then test. Each of 999 trail packets redraws all runs in panel/start order. Each trial compares all three digit positions. Primary JSON run triples give panel index, start and length. Score arrays use a,b,c and E4,W4,E5 order. Null quantiles are min, median, 95th, 97.5th and max (floor index on n−1). Association rows give agreements, triple count and centered sum by side. There was no text decoding or fitted-key recovery.

## Results

### Primary screen

The carriers agree on all 1,036 raw glyphs. The 19 runs give 341 train triples (45,17,27,75,80,97) and 70 test triples (39,14,17). There are 45 distinct held middles. Every held middle occurs in training. For a,b,c respectively, 48,50,44 test triples have both marker states represented at their middle in training.

| Preceding digit | E4 | W4 | E5 | Total gain, nats |
|---|---:|---:|---:|---:|
| a | −4.7000 | −2.2147 | −2.7510 | −9.6658 |
| b | −7.5763 | −2.3296 | −1.2040 | −11.1099 |
| c | −3.7423 | −1.3186 | −2.7305 | −7.7915 |

The largest total lost on every held panel. With the three-way maximum repeated inside each trial, 755/1,999 shuffled scores and 718/999 Euler scores reached it. Inclusive plus-one p values are .378 and .719, both failing Holm. Respective null medians were −8.123 and −7.296. Direct log evaluation, aggregated test counts and independent CSV products agree within 1e−10.

For a plant let z indicate neutrality, h indicate its rank-specific preferred target. The realized check sums Σzh − (Σz)(Σh)/n over middles on each side. Relative to the original order, agreement counts rose on 24 training and 18 test sides. Centered sums were positive in 23 train and 18 test sides, jointly 18/24 (six per feature). Only 9/24 had the intended winner. Maximum totals ranged from −8.935 to −5.933. **0/24 passed**, including 0/18 with verified direction. Choosing the best of 256 draws was heuristic. The next certificate covers even untried orders.

**Plant search audit (Follow-up 12).** In the expanded graph, a fixed external edge goes from an outgoing target-status port to an incoming marker-status port. A local contingency table specifies the internal edges linking the ports. All degrees balance, so connected support is sufficient. The search reconstructs an actual path for every optimum. Direct enumeration agreed for 408 small case-runs. Only one of 456 run optima fell below the sum of independent vertex maxima (case 21, W2, 49 vs 51). The original search reached the true maximum agreement on **24/24 test sides and 22/24 train sides**. Cases 3 and 21 each missed two training agreements. This certifies the strength of the search for that objective only. The binary agreement count can be dominated by the more common state.

### Why the positive signs were impossible (Follow-ups 1, 3, 4)

Each traversal pairs incoming and outgoing edges at each middle. A dummy edge accounts for each missing end neighbor. Allowing disconnected cycles relaxes real traversal constraints. For a fixed digit and middle we can exhaust the local bijections run by run, pool the resulting training counts and maximize the test contribution. Contributions at different middles add. This gives an upper bound because all real paths are included. Columns below maximize separately, so a row need not be jointly attainable.

| Digit | E4 ceiling | W4 ceiling | E5 ceiling | Pooled ceiling |
|---|---:|---:|---:|---:|
| a | −1.6286 | −0.7876 | −1.8482 | −4.4074 |
| b | −5.0460 | −2.3296 | −0.0138 | −7.5564 |
| c | −3.0074 | −0.7125 | −2.6187 | −6.6262 |

The independent CSV route assigns missing and neutral predecessor slots to fixed departures by combinations. It compares exact products of q/p. Even the nearest ceiling is 75006953125/76046294016 < 1. This bounds the *increment over add-one*, which can lose accuracy when the split reuses the same counts and sharpens the prediction. It does not bound conditional information in general.

At the primary split and **every** common positive split strength, the upper bounds on gain divided by t are at most −2/3 for a on E5, −71/30 for b on W4 and −151/120 for c on E5. The rational intervals in strength.json cover [0,1] and both constructions produced identical terms. Separately, at strength five all 252 split-feature cells have a negative ceiling on at least one held panel. Even pooled ceilings are nonpositive for 81/84, 84/84 and 84/84 splits respectively. These two extensions make separate claims.

### What the trail null can move (Follow-ups 8 and 9)

A valid exit ordering reserves a last exit toward the terminal-rooted tree at each nonterminal. Uniform outgoing-edge walks with loop erasure sample these trees with constant probability per labelled tree because every tree uses one edge per nonterminal. Shuffle the remaining exits uniformly. Each unlabelled path has the same number of edge labellings. The initial sampler and the independent cycle-popping sampler matched all five exhaustive supports (6,10,14,8,2 orders), with largest cell deviations 3.86 and 2.28 binomial SD or less over 20,000 draws each.

For outdegrees d and terminal r, the directed out-Laplacian minor deleting r counts the trees. Multiply by the product of (d−1+[vertex=r])! and divide by the product of directed edge multiplicity factorials. Direct enumeration agreed for 17 runs. The other two have 1,387,968 and 92,759,007,168 paths. Held support is just 8 × 1 × 1 × 1 × 1 × 1 × 2 = 16. In particular W4 is immovable. Multiplying the per-run local table bounds gives upper limits of 37,748,736 distinct relevant table combinations for a, 6,291,456 for b and 8,192 for c. These are upper bounds because choices at different vertices can conflict.

Of 48,695,111,345,162,444,718,735,360 joint orders, many give identical scores. Contracting the edge pairs at each variable vertex, discarding isolated subtours and counting completions leaves 8, 2, 432, 8, 171, 1344, 8 and 2 distinct joint table states on the eight variable runs. Their masses match the unprojected counts. The remaining runs change no relevant table. For each fixed interaction across groups of runs, multiply rational likelihood ratios and count the event that **all** three products fall below the observed maximum by a three-dimensional cumulative table. The complement contains **35,570,334,100,640,320,439,451,648** orders, exact inclusive p=.73047033. This agrees with the simulation to within one simulation standard error. The independent combination from CSV and the same projection file gives identical integer counts. Exact ties contribute .00304141 of all orders.

Finally, even unlimited choice of one binary label per triple leaves **114/411** unavoidable errors for a deterministic two-output rule, by keeping only the top two central outcomes per middle. Fixed a,b,c require at least 187,187,196 errors respectively, even allowing the best separate output for every middle and state on the entire sample. Exhaustive output pairs reproduce these minima. The 24 deterministic distributed plants have zero such errors at their planted features. A second reading need not fix the next pupil, so this stronger constraint has narrow scope.

### Which controls worked (Follow-ups 2, 5, 6, 7, 10 and 11)

For synthetic pairs, a blank means the paired uniform Euler reordering of the generated graph. Its edges can retain evidence about the synthetic rule. The shuffle reference breaks that graph structure.

| Control family | Correct detections | Blank shuffle p≤.025 | Blank passes, both tails and signs |
|---|---:|---:|---:|
| Repeated hub | 24/24 | 4/24 | 1/24 |
| Deterministic distributed | 24/24 | 24/24 | 5/24 |

The repeated-hub control passes. The distributed case has strong gains (19.73 to 27.71 nats), with both marker classes in training for 27–52 of 70 test triples. But 5/24 blank passes breach its prespecified limit of two. With 240 fresh cycle-popped blank packets, the shuffle tail alone was ≤.025 for 236 and ≤.05 for 239. The Euler tail was ≤.025 for four and ≤.05 for 14. **14/240** passed jointly, below the diagnostic cutoff of 19 (binomial upper tail .3157 at .05). This audit found no excess by its rule. It leaves the original failure in place. The label shuffle alone was a poor reference for these particular graphs. In calibration.json each row records winner, total, smallest held gain, shuffle p, Euler p and joint pass.

The paired leave-one-panel-out check had 0/24 detections and zero joint passes. Minimum shuffle and Euler tails over plants were .045 and .030 respectively, both above the first Holm cutoff. The independent score averages every possible replacement marker within each held middle, giving the same centering by linearity. The qualification failed and no paired Eye score was computed.

| Missed neutral marks | Preferred outcome among neutrals | Realized both sides | Intended winner | Both tails pass | Winner gains on all three | Correct detections |
|---|---:|---:|---:|---:|---:|---:|
| 0% | 1756/2366 | 24 | 24 | 18 | 2 | 1 |
| 25% | 1358/2365 | 23 | 23 | 9 | 2 | 0 |
| 50% | 969/2365 | 20 | 21 | 2 | 0 | 0 |
| 100% | 163/2371 | 3 | 7 | 0 | 2 | 0 |

Counts in the last five columns are out of 24, with separate criteria. At most three generation attempts were needed for any run. Even without deliberate omissions, the endpoint and remaining inventory sometimes force other outcomes. No arm reached 18 correct detections. No packet passed in the no-distinction arm. The stark difference between detecting the direction and passing the signs motivated the separate calibration comparison.

On **48 fresh charts** at zero omission, each score chose the intended digit 48 times. The planted association check passed on 46. The original score had all signs in 5 cases and 5 detections. Comparing q to its own marginal r had all signs in 35, passed both signs and tails in 29 and achieved **28 verified detections**, below 36. Neither score passed on any of the 48 full-omission packets. The exact product replay splits the mean intended-feature gain as follows.

| Zero omissions, mean nats | E4 | W4 | E5 |
|---|---:|---:|---:|
| Marker contribution log(q/r) | 5.105 | 0.907 | 0.960 |
| Smoothing change log(r/p) | −0.435 | −1.363 | −1.208 |
| Original log(q/p) | 4.669 | −0.456 | −0.248 |

In these synthetic cases the average smoothing penalty outweighed the marker contribution on the two shorter test panels. This illustrates why gain over the unsplit estimator can fail even with useful conditional predictions. The alternative did not qualify and was never scored on the Eyes.

## Limits

* UNCLEAR for contextual reading. The primary score is structurally unable to pass the specified matched controls. This also prevents using its negative signs as evidence against a previous-sign marker. The imposed binary feature, five-way response, framing and split are only one implication of the historical analogy.
* All certified bounds condition on the published data and the stated constraints. They do not predict how often a graph with these properties would arise from a cipher. Shuffling within a middle and side treats triple records as exchangeable and need not produce a valid glyph stream. Euler randomization answers a different, more conditional question. Neither repairs prior exposure of all nine panels.
* Synthetic positives establish behavior only for the stated laws. Negative controls retain whatever dependence is encoded in the edges. No claim about omission rates, language, plaintext, keys or the existence of an actual mark follows.

## Next

No further W487 run recommended. The exact sign obstruction covers every reordering on the stipulated graphs, every six/three split at strength five and every positive strength at the stipulated split. The synthetic checks also address incomplete marking and a change of baseline. Further attempts would require a different prediction or evidence outside the prescribed windows. This is why the work stopped before an hour.

WORK_SUMMARY id=W487 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=38
