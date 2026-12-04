# W250 — Test reordered triples against exact bigram controls (Codex worker, GPT-6.2 Sol, 2026-12-04T04:49:23Z–2026-12-04T05:24:16Z UTC)

## Result

The fixed mask left one reordered triple, shared by E3 and W3. The sampled directed-bigram tail was .560, and the exact tail was .52506.
The available transitions can support only three witness keys, all involving W3. Two disjoint panel pairs are impossible under the declared reference.
The calibrated decision is **UNCLEAR**. It detected 15 of 24 plants against the required 18, and 0 of 24 matched controls. Exact recalculation confirmed both counts.
The screen measures literal three-glyph orders outside the protected regions. Grouping by latent labels, longer units and plaintext remain unresolved.

## Test as fixed before running

Recorded at 2026-12-04T04:51:33Z, before generating the synthetic packets or reading the derived Eye sequences. The prior W056 result is public and informed the choice of statistic.

Use the derived CSV in natural panel order E1, W1, E2, W2, E3, W3, E4, W4, E5. Drop raw index 0 only, keep glyph 66, and use zero-based body offsets. Copy W056's mask exactly: [0,24) and the union of both endpoints of P01–P18 in the passage atlas. Scan all contiguous width-three windows wholly outside the mask. Require three distinct literal glyphs and count one witness for each unordered panel pair and unordered glyph set with two different orders. Use the total witness count as the single inferential statistic, with all 36 unordered panel pairs and all eligible starts in the menu. Independently require two witness pairs using four different panels. Reconstruct the physical bodies from the triangle rows in messages.json and replay all eligible starts, distinct triples and supporting start pairs by direct comparison using W056's independently merged intervals.

Use 399 independent packets from the endpoint-fixed Euler reference, drawing each maximal unmasked run independently with the existing EulerSampler, in natural panel order and ascending run coordinates. Keep identity draws. Verify every run's endpoint values and directed bigrams, plus every masked cell, full-body histogram, full-body directed bigrams and no adjacent repeats. Report run and packet changes and unique draws, the observed qualifying triple's position/order retention and witness retention. Compare with the width-three component of the original W056 399 histogram/no-double draws using its original seed and exact algorithm. This comparison receives no decision credit. No opening-inclusive, alternate-width or pair-only tail.

Before Eye scoring, run 24 fresh synthetic packets at the same nine lengths and mask. Every case uses two disjoint pairs, chosen by taking the first four indices of a uniform sample without replacement among panels with a run of length at least 19 and pairing consecutive choices. In each pair's longest run (earliest on ties), insert opposite orders of one nominated triple, (77,78,79) or (80,81,82), at a uniform start with one free-run cell preceding and following the insertion. The inserted string starts a,b,c,b and then visits six distinct detour glyphs d and returns to b after each one. The opposite order uses c,b,a,b and the same rule with its own six detours. The six detour glyphs in each leg are sampled from 24..76 other than 66 and occur nowhere else in that body. The nominated glyphs are reserved globally and only occur in their intended legs. This creates seven reorderable excursions at b, one of which starts the nominated window. Fill other cells left to right with uniformly drawn allowed labels, skipping the prior label and any immediately following assigned label. The shared protected opening is 66 plus a case-random permutation of 0..22. Other masked cells and all run endpoints use the same fixed 24-label pool. Remaining positions draw from 0..76 excluding that leg's detour glyphs.

Build a matched control for each case by independently relabelling the second leg of each planted pair across its whole body. Fix all labels present in the protected opening, other masked cells and run endpoints. Draw uniform permutations of the other labels in 0..82, rejecting if either nominated unordered set is still present in eligible windows in that relabelled leg, with a 10,000-proposal cap. Check directly that each control retains the eligible within-panel counts and positions up to relabelling, including the relative number of repeated labels, and that no panel pair still shares either nominated set. Its 99-draw conditional reference is the pushforward of the plant's same 99 Euler packets under the same bijections. Both arms thus have uniform marginal references, with matched motion by construction. Check invariants on both arms. Use Python Random seeded by the string W250|arm|case, with zero-padded case numbers 00–23. Arm names are plant, label-1, label-2, plant-reference, eye-reference (case 00), and tiny. Retain the existing sampler guard of 200,000 Wilson steps per run draw. The reference draw counts are fixed with identities and ties retained.

For the 24-case tiny-trail oracle use 12 explicit sequences in oracle.py and a deterministic seeded relabelling of each. Before opening the Eye input, exhaust distinct vertex trails by retiring one count at a time and separately exhaust labelled outgoing-edge orders by walking each from the fixed start. Require identical supports, constant parallel-edge lift, and 2,048 Euler draws per case within support and every supported string seen. Check the maximum binomial standardized deviation from the expected uniform frequency across each case is at most six.

A packet detects when its inclusive upper tail (1 + number of reference scores at least as large as observed) / (1 + draws) is at most .05 and its observed witnesses contain two disjoint panel pairs. All sampled reference scores equal to the observed score is operationally unpowered. A SIGNAL requires detection on at least 18/24 positives, at most 2/24 relabelled controls, and detection on the Eyes with no unresolved replay or reference failure. With qualifying controls and a nondegenerate Eye comparison, failure of the Eye criterion is NOTHING for this targeted excess. Failed power, a degenerate Eye reference, or incomplete verification is UNCLEAR. Neither synthetic controls nor this test supply plaintext or recovery-gate credit.

Overlap checked in IDEAS.md, the research map and the item queue. W056 used this mask and counted both widths under a histogram/no-double model. W107 moved the start to fixed physical row boundaries and screened longer repeat-rich groups. The 900-O07 trial counted exact reversals at separated starts. The earlier conditional lag-four study used exact bigrams but scored equalities at lag four. W089 and W214 used the Euler sampler for different outcomes. W250 preserves directed counts inside every eligible run and isolates the width-three cross-panel statistic. The I2256-14 checker and atlas are the public provenance for the test and mask. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [Item queue](IDEA_QUEUE.md) · [Checker](../check/CHECK_2256.md) · [Atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

### Follow-up 1 — Count the exact conditional score distribution

Recorded at 2026-12-04T04:55:27Z, before scoring the Eye input. Use the same input, mask and score. First enumerate every possible adjacent pair of directed edge types in a run. Keep distinct-label orders that can contribute to one of the 36 panel-pair comparisons with a different order of the same set. For each such order in each run, calculate exact occurrence probability under the uniform trail distribution. Derive counts from the directed last-exit tree formula. Require an endpoint-fixed connected residual graph after contractions and count the chosen edge instances as labelled. Independently cross-check the original run counts with a full matrix-tree cofactor and the 24 tiny supports with complete vertex-trail enumeration.

The joint calculation uses atomic events requiring consecutive labelled edge instances. If prescribed links have incompatible successors, incompatible predecessors or a directed cycle of links, the prescription gives zero linear trails. Otherwise contract maximal chains and count the resulting labelled trails. Check exact single-order probabilities by an independent inclusion-exclusion formula that chooses k incoming instances, k outgoing instances and their k! pairings. Recover the distribution of occurrence flags by subset inversion and combine independent runs, then score each packet flag state by the fixed rule. Repeat the final aggregation by summing separate panel-pair contributions and checking the four-panel disjointness rule. Drop impossible atomic events and whole order flags already guaranteed by a single event. Cap the joint calculation at 16 remaining atomic events in a run, 250,000 total evaluated subsets, 250,000 intermediate packet flag states and 900 seconds elapsed. If capped, retain the exact run counts and individual occurrence probabilities, and use the largest exact product between different orders in distinct panels as a lower bound for P(score ≥ 1). Compute the exact inclusive tail at the observed score only if the distribution completes. Compare the sampled tail with the exact value and the observed witness's retention with its exact probability or available lower bound. A constant distribution is unpowered. These are checks on the original conditional reference and do not replace the primary 399-draw decision rule.

Implementation fixed at 2026-12-04T04:58:17Z before running this follow-up. The 24 tiny cases test every three-distinct-label order individually and the first five graph-admissible orders jointly. Four explicit small packets in exact.py exercise grouped scoring and disjointness under complete packet-trail enumeration.

### Follow-up 2 — Audit whether the two-pair rule has any conditional support

Recorded at 2026-12-04T04:59:47Z after the primary and exact results, before running the support audit. Keep the same width, eligibility, mask and witness definition. Read the physical rows independently of the CSV. Enumerate all C(83,3) label sets and six orders, testing whether both constituent edges of each order are available in a common run. Compare different orders for each panel pair independently of the directed two-edge-path generator in exact.py. Enumerate all disjoint pairs of witness edges and verify the full graph's matching number. This graph is a necessary-condition support bound, even if a particular two-edge path cannot complete a trail. In the exact run-wise case, require agreement on both the candidate keys and their possible orders with Follow-up 1.

Compute the same bound under two fixed relaxations. In pooled runs, allow all unmasked-run directed edges within a panel to be redistributed across its runs with fixed endpoints, lengths and mask. In the boundary relaxation, also allow edges that touch exactly one masked cell to move by releasing run endpoints while still fixing all masked values, lengths and pooled full-body directed counts. Edges between two masked coordinates are consumed and cannot enter eligible triples. Count a graph-only exclusion only if the upper bound contains no two vertex-disjoint edges. If it contains two, that merely identifies an unrealized candidate for this follow-up. For both relaxed cases, report the exact new pair/set keys and which assumptions created the difference. These are support bounds for the same statistic, with no new tail or Eye decision.

### Follow-up 3 — Diagnose two-pair sensitivity with exact-table erasures

Recorded at 2026-12-04T05:01:27Z after the primary result and before running this synthetic follow-up. The primary 15/24 calibration remains fixed. Make 24 fresh nine-panel synthetic backgrounds and four paired plant levels with k = 0, 1, 6 or 10 exchangeable detours at each planted center. Choose a footprint of 24 cells, with one run cell on each side, in the longest run of each of four distinct eligible panels. Reuse the primary opening/mask/endpoint pools and the two reserved nominated sets. Hold the background, motif coordinates, pair assignments and twenty distinct detour glyphs per leg constant across levels. In every level the first four motif cells are a,b,c,b. Append ten two-cell slots, keeping d,b in the first k slots and using the otherwise unused d,e labels in the remaining slots. Reserve all twenty detour labels from that leg's background. The b,c,b excursion and k b,d,b excursions can appear in any order before leaving b via its only exit. Independently count the exact occurrence probability for each nominated leg and require 1/(k+1).

For each k > 0 form an exact-table erasure by exchanging the c excursion with the first d excursion on the second leg of both pairs. This destroys both nominated witnesses while preserving the original graph, run endpoints, mask and eligible lengths. At k=0 the nominated directions are forced and there is no erasure arm. In all four levels assess a second negative by taking one independent uniform Euler packet as an observed null. For each of the 96 graphs draw one fixed 99-packet reference shared by its observed positive, erasure and uniform negative, retaining identity draws. Use per-case Random strings W250|dose|case, W250|dose-reference-k|case and W250|dose-null-k|case. Check exact bigrams and every observed score, and replay the first reference draw in each bank independently by pairwise comparison. Report both the original decision rule and a secondary synthetic-only test whose score is the witness count when there are two disjoint pairs and zero otherwise. Use the same inclusive .05 cutoff. A level qualifies for a rule with ≥18/24 positive detections and ≤2/24 in each available negative comparison. Count a material power gain for the secondary rule only if it gains at least six positive detections across k=6 and k=10 while retaining the negative limit in both levels. Also report the oracle tail for the conjunction of the two nominated witnesses, (k+1)^-4, to distinguish erased signal from nuisance matches. No change to the Eye statistic or verdict.

### Follow-up 4 — Regrade the original conditional power with exact tails

Recorded at 2026-12-04T05:01:27Z before running this follow-up. Regenerate the original 24 plants and their matched controls with the same seeds and verify each against the original score and pair receipt. Apply Follow-up 1's exact distribution to all 48 types. Budget up to 12 elapsed seconds per packet and 600 elapsed seconds overall, with the original 16 atomic events, 250,000 evaluated subsets and 250,000 states limits still in force. If capped, retain the sampled result and leave its exact classification unknown. Keep the .05 cutoff, disjoint rule and 18/24 and 2/24 thresholds. Tabulate crosses of .05, unpowered exact types, and the interval of possible exact detection counts if any packets cap. This tests whether 99-draw fluctuation can account for the original failure. It does not revise the fixed classification.

### Follow-up 5 — Measure how much masking must change to enable two disjoint pairs

Recorded at 2026-12-04T05:04:05Z after the graph support audit and before running this follow-up. This is a deterministic sensitivity check on the fixed mask, with no tail and no change to the Eye decision. Count the minimum number of additional body cells made eligible across four distinct panels to admit two disjoint reordered-triple witnesses. Check three fixed release menus: atlas cells only, opening cells only, or either. First calculate the unrestricted minimum for literal triples already in the physical bodies. Then require exact feasibility under the endpoint-fixed Euler null after any release, which can create new orders. Use all full-body two-edge paths as a candidate superset. For each panel enumerate every contiguous subsequence of originally masked positions of length 0 through 12, skipping forbidden cells for the relevant menu. Only the maximal run containing a candidate occurrence matters, so any feasible occurrence achieved by at most 12 released cells has a representative in this enumeration. Compute the cheapest release per panel and order, test any possible order by exact edge contractions, and combine costs over different orders and disjoint panel pairs. Use 300 elapsed seconds for the main Eye calculation. A witness costing ≤12 proves the minimum when candidates of lower cost are exhausted. An exhausted bound with no cost ≤12 proves only the bound, and an incomplete enumeration leaves the minimum unresolved. Give a literal release and independently re-emitted full exact-bigram trail for any finite minimum.

Validate the minimum and impossibility logic on 24 tiny four-panel packets with two masked cells per panel. Use a brute force oracle across all mask subsets and all distinct trails of each resulting run. Require agreement in all three release menus, including at least one minimum of zero, one positive finite minimum and one infeasible case. This follow-up tests how sensitive the conditional support certificate is to the original mask. It does not award credit for witnesses using known shared regions.

### Follow-up 6 — Finish the capped exact power case by retaining only live flags

Recorded at 2026-12-04T05:06:50Z after the exact recalibration, before running this independent aggregation. Keep Follow-up 1's exact graph probabilities and Follow-up 4's state and elapsed limits. At each step select the next run that leaves the fewest previously introduced order flags live for unfinished keys, breaking ties by projected run states and original run order. Finalize a key when every factor capable of adding any of its flags has been processed. Forget flags no remaining key can use. Carry the finalized witness count and the panel-pair edges only until two are disjoint. Require parity of the exact score-and-disjointness distribution on every completed calibration type and on the fixed Eye graph before using the method to resolve the original capped synthetic type. Remain UNKNOWN on a cap. This tests a different exact aggregation method under the same state limit, with no change to the original result.

### Follow-up 7 — Compare the support bottleneck with topology-matched label controls

Recorded at 2026-12-04T05:06:50Z before running this structural comparison. Keep the W056 mask. Independently of observed order, enumerate all directed two-edge paths in each run and use exact contraction counts to retain only three-distinct-label orders that occur in at least one endpoint-fixed trail. Two panels support a witness if they can realize different orders of a common set. Disjoint pairs use independent panels, so the maximum matching of this panel graph is the exact maximum number of disjoint witnesses achievable. Measure this support on 399 independently relabelled packets in each of two arms: fix all labels in that panel's masked cells, or fix only its 24-cell opening's labels. In each arm permute the remaining labels uniformly within the panel from the 83-symbol universe and use seed W250|support-mask|00 or W250|support-opening|00. Preserve identities. Relabelling commutes with the exact trail set, so precompute per-run support once and relabel it for each draw. Verify the transformed support on the first two draws in each arm by recomputing exact feasibility from the renamed graph. A single shared bijection across all panels must leave the witness graph unchanged. Independently test maximum matching by enumeration on all 2^6 graphs on four panels and verify projected candidate keys against direct support-set comparison for every draw.

Report the distribution of attainable disjoint pairs, counts of full candidate graphs with no matching of size two, and the number that attain two or more. The fixed menu has two topology-preserving relabelling arms with 399 draws, one graph statistic and one invariance check. This calibrates whether a blind spot of this size is usual when aligning sparse transition graphs across panels. It is descriptive, with no new signal threshold or Eye decision.

### Follow-up 8 — Plant by rerouting ordinary transition tables

Recorded at 2026-12-04T05:10:12Z before generating this fresh synthetic cohort. The detour controls hand-build a graph around each signal. Test the stronger question using 64 ordinary no-double carriers with the same nine lengths and mask, one shared synthetic 24-cell opening with 66 followed by a permutation of 0..22, and independent uniform choices from 0..82 after the opening, excluding the previous label. Select only cross-panel witnesses with both ordered occurrences truly mobile under the exact reference, meaning each has exact probability strictly between zero and one. For each carrier with a feasible pair of disjoint witnesses, choose the assignments with the smallest and largest exact joint probability of the four nominated orders, breaking ties lexicographically. Keep carriers without such an assignment in the cohort denominator and mark them unsupported.

Generate each positive without changing a single directed count or run endpoint. In each of its four selected panels, sample a uniform trail packet conditional on presence of the chosen order. For this, choose a run with probability proportional to the expected number of occurrences of the order, then draw that run with a distinguished required two-edge adjacency by replacing it with a unique auxiliary vertex. Expand the vertex back to the middle glyph, draw untouched runs uniformly, and accept the resulting panel with probability 1 divided by the number of eligible occurrences of the order. The proposal weights trails by their number of occurrences, and the acceptance corrects that weight. A negative for each positive preserves directed bigram counts and resamples the second leg of each pair conditional on absence of the nominated set in that leg. Sample this by ordinary conditional rejection, reporting an unavailable erasure at 2,000 proposals. Also draw an independent uniform observed control per carrier. For each carrier use one independent fixed 99-packet reference shared by both selectors and their available controls. Refer to the case-seeded arm strings and 2,000 proposal cap in conditional_power.py. Keep identities, verify each packet, and independently replay all observed scores plus the first draw of each reference bank.

Before the cohort, check the presence sampler against complete enumeration on 24 tiny panel cases, including panels with several runs and parallel edges. Require exact agreement on support and inclusion probability, all supported conditioned trails observed in 2,048 draws, and maximum standardized frequency deviation ≤6. On the 64 full carriers compare the primary and synthetic disjoint-score rules separately for both selectors. To qualify on this cohort a rule and selector need at least 48/64 positive detections, ≤5/64 uniform false detections, at least 48 completed exact-table erasures, and at most five erasure detections. Report results against both the full denominator and the number of supported carriers. No planted recovery gate or Eye decision changes.

### Follow-up 9 — Preserve adjacency while releasing its direction

Recorded at 2026-12-04T05:13:38Z before generating this additional reference. Keep the primary bodies, masks, eligible starts, endpoints and score. Relax only transition direction. Draw 399 Eye reference packets, with one uniform trail per run and packet from the exact per-run multiset of unordered adjacent pairs. Add a distinguished closing edge from end to start, uniformly pair incident half-edges at each vertex, and accept only a single circuit. Traverse that circuit starting along the closing edge from end to start. A full labelled linear trail specifies exactly one such pairing, and every vertex trail has the same parallel-edge multiplicity. Therefore the accepted vertex trails are uniform. Keep identities and cap at 10,000 proposals per run draw. Check unordered bigrams, endpoints, full histograms, masked cells and no repeats throughout. Replay every Eye score by independent direct comparison. Repeat 99 draws for each of the original 24 plants and their matched relabelled controls, using the same two-disjoint-pair and .05 rules. Use W250|unordered-eye|00 and W250|unordered-reference|case. This is a fixed descriptive contrast against the directed and W056 histogram references.

Validate the unordered sampler on the same 24 tiny trails by independently exhausting distinct vertex trails and labelled half-edge pairings. Require identical supports, constant parallel-edge multiplicity, all support members seen in 2,048 draws, and maximum standardized frequency deviation ≤6. On the Eye graph, also decide whether disjoint witnesses become possible when orientations are released. For each graph-admissible order, replace its two edges with one forced directed edge, check connectivity, and solve the remaining undirected orientations by matching edge instances to vertices' required exit capacities. Check the orientation test against brute trail enumeration on the tiny controls and with explicit re-emission on any graph-only matching witness. Compare the number of attainable pairs and observed null frequencies. An incomplete draw bank remains UNKNOWN. This does not revise the frozen Eye classification.

### Follow-up 10 — Separate whole-witness mobility from four mobile ordered legs

Recorded at 2026-12-04T05:16:41Z after the 64 ordinary carriers yielded no all-four-mobile assignment, and before this exact recalibration. Reuse those same 64 carriers and keep all masks and directed tables. Count how many support two disjoint witnesses at all, and how many support two disjoint witnesses that are individually possible to erase. A witness is mobile if its exact probability as a panel-pair/set key is strictly between zero and one, regardless of which leg can move. Compute the exact all-menu score distribution and each key's probability from the per-run occurrence factors. Among disjoint mobile-key pairs select the rarest and most common conjunction by exact probability, breaking ties lexicographically.

For each fixed pair, compute the exact probability of detection under both rules conditional on both nominated keys being present, and the exact negative detection probability conditional on both being absent. Use the same inclusive .05 cutoff. Check independence by verifying that the joint positive and negative probabilities equal the products of the two single-key probabilities. Check unrestricted score distributions against the live-flag aggregation on the first four carriers and all carriers supporting a disjoint mobile pair. Keep the 16-atomic, 250,000-state and 250,000-subset limits with 12 elapsed seconds per carrier and 600 elapsed seconds overall. Report caps as unknown, aggregate conditional power only over supported complete graphs, and retain the full denominator for carrier support. This diagnoses the criterion that made the previous cohort unpowered, with no change to the Eye test.

### Follow-up 11 — Count exact retention at the observed physical positions

Recorded at 2026-12-04T05:18:37Z before this mobility audit. Keep the two observed ordered legs and their original maximal runs. Count exact retention of each order anywhere in its run and at its observed body start. To count a fixed start, reserve the two edges of the ordered triple, exhaust compatible distinct vertex prefixes up to that start, and sum the exact unlabelled suffix counts. Reverse the run and order if the suffix side is shorter. Cap the fixed-position enumeration at two million visited prefix states per run and 180 elapsed seconds total. Require parity against full enumeration at every position for every possible distinct order in the 24 tiny trails and against the full enumeration of the E3 run. For each of the two runs also take 4,096 draws conditional on the observed order being present using the sampler validated in Follow-up 8. Use W250|mobility-present|04 and W250|mobility-present|05. Independently check all position slices, and compare the empirical observed-position rate with its exact conditional value. If a location count caps, retain the exact anywhere probability and report the location result unverified. These are diagnostics for the single observed witness, with no tail for the retrospectively selected physical starts.

## What was run

Run from the repository root with Python 3.9.6 and `-B`. Each command was serial and numerical thread limits were set to one. At most two commands ran concurrently. The primary synthetic controls ran at 04:54:13–04:55:08 UTC, before the Eye command at 04:55:32–04:55:38 UTC. The main and follow-up receipts record UTC times, settings, counts and per-run details.

A separate clean-process rerun reproduced the complete primary Eye and controls receipts except for timestamps and elapsed times. The 19 JSON receipts total 1,365,594 bytes. The largest is 396,494 bytes.

| Commands after `python3 -B` | Coverage | Elapsed seconds |
|---|---|---:|
| `scripts/work/W250/screen.py controls`, then `eye` | 24 tiny cases × 2,048 draws, 24 matched plant pairs × 99, 399 Eye packets plus 399 W056 comparisons | 54.25, 6.46 |
| `scripts/work/W250/exact.py audit`, then `eye` | Exact 24 tiny supports, four exhaustive tiny packets, directed Eye distribution | 1.79, 0.42 |
| `scripts/work/W250/support.py` | 91,881 unordered sets × six orders × three support layers | 2.40 |
| `scripts/work/W250/dose.py` | 96 graphs × 99 references, 384 exact leg checks | 72.89 |
| `scripts/work/W250/regrade.py` | Exact recalculation on 48 original plant/control types | 38.01 |
| `scripts/work/W250/mask_cost.py audit`, then `eye` | 72 tiny mask comparisons, 5,289 Eye run variants | 0.13, 0.60 |
| `scripts/work/W250/frontier.py` | Same 48 control types and the fixed Eye graph | 23.34 |
| `scripts/work/W250/support_controls.py` | Two 399-draw relabelling arms with exact feasibility | 143.16 |
| `scripts/work/W250/conditional_power.py audit`, then `trial` | 24 tiny conditioned types × 2,048 and 64 ordinary carrier graphs × 99 | 9.58, 50.25 |
| `scripts/work/W250/unordered.py audit`, then `eye` and `controls` | 24 tiny cases × 2,048, 399 Eye packets and 24 matched plant pairs × 99 | 3.24, 10.31, 60.95 |
| `scripts/work/W250/conditional_risk.py` | Exact whole-key support and power on 64 ordinary carriers | 9.73 |
| `scripts/work/W250/position.py audit`, then `eye` | 3,564 independent tiny position/order checks, both Eye legs × 4,096 conditional draws | 0.13, 8.04 |

Primary implementation freeze:

```
2026-12-04T04:54:10Z
b93e78faa9deb8a01775e4c80ae2a28adf245ddb3b399b15d0bb533864527672  scripts/work/W250/screen.py
5dba50c92ccad637a497db93deb20cf0ec580082b60ef857c22d67a42ac38501  scripts/work/W250/replay.py
9843774a56773c55261716f731506e9b900b42f0ca002fd60e0e2a00d3960388  scripts/work/W250/oracle.py
73d0b5a7353080c1ee7eb031bf42f80db2fcab39c67511acc6f137f1ae2266c6  scripts/lag4_isomorph_precision.py
fc0695fb1e63af47b65da9aae278b96fb7f36462ee9cb32e8ea09f03179632d8  scripts/work/W056/screen.py
64493a45b9ef81beb470467b43d07ab9183f478a51407f98a5169e9e7223987b  scripts/work/W056/replay.py
```

## Results

### Fixed Eye score and calibration

The mask covered 579 of 1,027 body cells. The 19 unmasked runs had 411 width-three starts, 407 with three distinct glyphs. The sole witness was E3 body `[114,117)` = `43 4 58` and W3 body `[38,41)` = `58 4 43`. The independent physical replay recovered all 411 eligible starts and every witness coordinate. The CSV-facing score and the direct pairwise score also agreed on all 399 directed references and the 4,752 synthetic arm packets. All reference identities were retained. All 399 directed Eye packets happened to differ from the original packet. Exact counts showed that 10 of the 19 individual runs were fixed. [Eye receipt](../../results/work/W250/eye.json) · [Control receipt](../../results/work/W250/controls.json)

| Total witnesses | W056 histogram draws | Directed Euler draws | Exact directed probability | Unordered Euler draws |
|---:|---:|---:|---:|---:|
| 0 | 200 | 176 | .474941 | 290 |
| 1 | 130 | 171 | .408943 | 95 |
| 2 | 54 | 50 | .107889 | 13 |
| 3 | 10 | 2 | .008228 | 1 |
| 4 | 5 | 0 | 0 | 0 |

The directed inclusive tail is 224/400 = .560. The original histogram and later unordered comparisons give 200/400 = .500 and 110/400 = .275. Exactly 15/24 primary positives and 0/24 matched controls detected. The 24 tiny directed types had 128 trails in total. Both exhaustive enumerators agreed, and the worst sampler deviation was 2.83 standardized units. The W056 histogram comparison reproduced all 6,599 proposals in its reported total. [Eye receipt](../../results/work/W250/eye.json) · [W056](WORK_W056.md)

### Exact support and physical mobility

The exact directed tail is 1,606,553,845 / 3,059,758,917 = .5250589633. Counting labelled completions and dividing out parallel-edge multiplicities gives 48,695,111,345,162,444,718,735,360 vertex packets. The three realizable keys have exact probabilities .231547 for E3–W3 `{4,15,43}`, .135574 for E3–W3 `{4,43,58}` and .282281 for W3–E5 `{25,40,61}`. The only two possible panel pairs share W3. The independent physical graph enumeration found the same keys and all six orders. Neither pooling the inside-run edges of a panel nor releasing the endpoints while keeping the masked cells fixed added a candidate key. [Exact count](../../results/work/W250/exact_eye.json) · [Tiny exact audit](../../results/work/W250/exact_audit.json) · [Physical support audit](../../results/work/W250/support.json)

| Observed leg | Directed draws retaining order anywhere in run | Directed draws retaining original start | Exact anywhere | Exact original start | Exact original start given order retained |
|---|---:|---:|---:|---:|---:|
| E3 at 114 | 107/399 | 7/399 | 24.9123% | 1.4035% | 5.6338% |
| W3 at 38 | 233/399 | 3/399 | 54.4207% | 0.4796% | 0.8813% |

The original witness survived somewhere in its two panels in 64/399 draws. Exact position counts took 138 and 970 prefix visits, respectively. E3's full 570-trail enumeration agreed. Under sampling conditional on presence, the original starts occurred 227/4,096 and 36/4,096 times, and the orders appeared at 22 and 82 different starts in the two samples. [Exact position receipt](../../results/work/W250/position_eye.json) · [Position audit](../../results/work/W250/position_audit.json)

### How the conclusion depends on the conditioning

- Forgetting direction added W2–W3 `{17,43,47}`, so the maximum matching was still one. The matching proof used feasible orientations and explicit trail re-emission for each realizable order. The 399 undirected packets used 15,861 pairing proposals over 7,581 run draws, with a maximum of 39 per draw. The same 24 plants gave 12 positive and zero control detections. Tiny exhaustive orientation and half-edge checks agreed on 192 vertex trails. [Undirected Eye](../../results/work/W250/unordered_eye.json) · [Undirected controls](../../results/work/W250/unordered_controls.json) · [Undirected audit](../../results/work/W250/unordered_audit.json)
- Changing the eligibility mask would matter. Three released cells are sufficient and necessary to make two disjoint pairs feasible under exact directed trails in each release menu. For observed literal slices the minimum is three atlas cells, and no opening-only release suffices. One literal certificate releases W1 body cells 41–43, combining E1–W1 `{19,42,48}` with the original E3–W3 witness. The exact Euler certificates separately re-emitted both pairs under their changed masks. [Mask-cost receipt](../../results/work/W250/mask_cost_eye.json) · [Independent tiny mask audit](../../results/work/W250/mask_cost_audit.json)
- After independent panel relabellings, 326/399 graphs still lacked two disjoint pairs with all masked labels fixed, and 319/399 lacked them when only the opening labels were fixed. Across the two arms the maximum matching was zero in 120 and 116 draws, one in 206 and 203, two in 66 and 72, and three in 7 and 8. All 64 tiny matching graphs passed. The two-pair bottleneck is common in these topology-matched controls. [Topology-matched controls](../../results/work/W250/support_controls.json)

### What the synthetic follow-ups established

| Exchangeable detours per leg | Positive detections, fixed rule | Positive detections, disjoint-score rule | Exact-table erasure detections | Uniform control detections |
|---:|---:|---:|---:|---:|
| 0 | 0/24 | 0/24 | Forced | 0/24 |
| 1 | 7/24 | 9/24 | 0/24 under both | 0/24 under both |
| 6 | 16/24 | 21/24 | 0/24 under both | 0/24 under both |
| 10 | 18/24 | 22/24 | 0/24 under both | 1/24 under both |

Every leg's exact occurrence probability was 1/(k+1). The disjoint-score rule gained nine detections at k=6 and k=10 while meeting the negative limits. It was evaluated on synthetic data only. Recounting the original plants and controls exactly gave 47 complete cases with no changed classifications. The one plant capped at 250,040 joint states. The live-flag aggregation agreed on all 47 histograms and on the Eye histogram, then resolved the capped plant using at most 544 states. Its exact tail was .54426, giving the original result of 15/24 and 0/24. [Dose study](../../results/work/W250/dose.json) · [Exact recalibration](../../results/work/W250/regrade.json) · [Live-flag replay](../../results/work/W250/frontier.json)

The exact conditional sampler passed 24 tiny types, including 14 with different positive occurrence counts. None of the 64 ordinary carrier graphs admitted a full assignment with all four ordered legs mobile. Exact whole-key analysis found 9/64 with any disjoint pair assignment and only 5/64 with both keys mobile. For those five, mean detection probability conditional on both targets was 9.06% under the rarest eligible assignment and 4.23% under the most common. Both synthetic scoring rules gave these same rates, and the exact rates conditional on erasing both keys were zero. All 64 calculations finished, with nine independent histogram comparisons. The engineered detours answer a power question for mobile planted signals. Ordinary sparse graphs often cannot supply those signals at all. [Conditioned sampler audit](../../results/work/W250/conditional_audit.json) · [Ordinary carriers](../../results/work/W250/conditional_power.json) · [Exact carrier power](../../results/work/W250/conditional_risk.json)

### Follow-up source hashes

```
2026-12-04T05:02:57Z
c65f0b99f77c03c9e805c4b14c1db94efc4ee04b5df44cebe05ef1116ddbd24d  scripts/work/W250/exact.py
38c746694885f52a9994eb53f4ea45fcfc9ffe01b02a66ea20a4cd3925deee6f  scripts/work/W250/support.py
45eea3d92e93007576e49dc1f67b959318e6c03694d36f327d0fde21ba6850b1  scripts/work/W250/dose.py
ad02e61014841578f03d7a58588738b888ce373acfe6ccb99070d53166d74a00  scripts/work/W250/regrade.py
```

```
2026-12-04T05:08:30Z
30413d3ae53a4086a66aa32bc3e76733fd71e390c52d4a80ef2c1a128caf81e9  scripts/work/W250/mask_cost.py
750814f6dd3a84cd92acd3d750007984b4480064520476d207afbe90fb5b57c9  scripts/work/W250/frontier.py
2c60a0ad7f4d5c430ebe9aa3b2ff6ac62b498312ab2cdc1587e946dab1065dfb  scripts/work/W250/support_controls.py
```

```
2026-12-04T05:12:23Z
2b8ea244336392847416cf72ff1bb0d548cf52e7fad55982d87359502109f7bf  scripts/work/W250/conditional_power.py
2026-12-04T05:15:50Z
50090deecdaf690c9cc364bba4be95595c86793f7eb94d635a902ef074a40d23  scripts/work/W250/unordered.py
2026-12-04T05:17:38Z
4d68240d99e920bba388d8217213214f7baca0fe6bf0118a54308bd057397e16  scripts/work/W250/conditional_risk.py
2026-12-04T05:19:35Z
2d732d020b891efe3a6fa7dc982f47bce013fa452c440ad70355b614f575d792  scripts/work/W250/position.py
```

## Limits

The tail is conditional on the fixed published mask and run tables. The atlas itself was created from these panels, and the reference leaves atlas discovery outside its probability model. The exact transition support certifies a limitation of this framing. It leaves hidden grouping rules, other windows, label correspondences and plaintext open. The limited positive calibration and the unattainable disjoint-pair criterion both constrain inference from the observed single witness. All investigated outputs were numeric glyph sequences.

## Next

With an independently motivated eligibility rule that predicts which four panels can supply two unrelated pairs, verify its exact support before drawing nulls and recalibrate using graph-preserving plants. About 60–75 minutes after such a rule is specified.

The early finish follows from completing the fixed test, eleven follow-ups and the independent receipts. The directed score distribution is exact, and both adjacency references have a verified support certificate for the missing second disjoint pair. Additional draws would only refine the descriptive unordered comparison.

WORK_SUMMARY id=W250 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=35
