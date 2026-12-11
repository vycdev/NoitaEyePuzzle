# W461 — Measure what injectivity trimming actually removes (Codex worker, GPT-6, 2026-12-11T21:58:30Z–2026-12-11T22:53:31Z UTC)

## Result

After the margin, conflict repair improved precision on 8/24 projected copy packets, short of the required 18. Median true-tie retention was 100%.
The repair removed 22 false and 37 true pairs and left 139 false pairs across the 24 packets.
It beat scattered removal. Comparable contiguous endpoint cuts did about as well in a 240-packet replication. Same-alignment repair alone showed a small reproducible advantage.
Deliberately introduced errors were preferentially removed, yet about 90–93% of those present after the margin survived.
Of 2,400 further packets, four lost exactly 23 ties. They lost 1–15 false ties each. The numerical coincidence cannot establish which Eye pairs are false or how many remain.

## Test as fixed before running

Fixed 2026-12-11T21:59:58Z. One confirmatory test. The question concerns the 23 additional drops from 269, so the baseline for the decision is **after** the four-position margin. Also report raw to margin and raw to final. No Eye glyph input, fit, historical practice answers or Eye truth inference. Use only the layout, widths and geometric removal lists of windowimply_2013_20261128/STAGE0.json and the windows of fixsize_2041_20261128/STAGE0.json under results. Reverse all occurrence cuts and restore four positions on both ends. Require 18 windows, 365 distinct direct ties, 269 after margins and 246 after replay of the archived cuts. See [2013](../WINDOWIMPLY_20261128.md) and [1969](../WINDOWJOIN_20261128.md). Targeted searches of IDEAS and research-map for windowimply, windowjoin, injectivity trim, I2242-7 and I2240-12 found no such paired calibration. Step 1969 measured raw precision 3244/3566 and membership 3150/3566 on ten other packets. W025 studied monotone maps. Checker notes 2240 and 2242 explain the units and missing truth.

Use 12 EN and 12 FI independent masters, 46100001 through 46100024 alternating, paired within master. Follow wj1969_cases.copied_draw using the middle half of each local Gutenberg Kalevala (5186, 7000), folded a–z plus space, tree P refresh at every child, direct component projection from its minimum cell for the plant only. Unprojected twin has zero injected copies beyond openings. Same Separator16 key within pair, 27 cyclically separated readers, random reset, space-only 16-site derangement after advance. Use ss1942 derivation labels source, plant/bank, plant/move. Retry key only (add 100000 per attempt to key master, cap 10000) until both have all 83 ranks, no within-body doubles and exact 36 fork lengths on 1027 cells. No selection on detections. Check paired openings, decrypt by position pushes, independently reconstruct source ties by graph traversal.

Reuse wj1969_windows.Detector and fs1883_geometry.scan on both twins, ordered lexicographically. At each diagonal beyond earlier-body prefix cuts take maximal partial bijections, width at least 24, at least three repeats beyond distinct labels, at most a quarter literal. Apply wi2013_model.choose_trim after symmetric margin 4. First sorted alignment conflict in increasing left clock (forward before reverse). Offer removing later then earlier conflicting clock from all covering spans via nonempty prefix then suffix combinations. Otherwise use wl2011_model.closure_conflict on opening-identified states, lifting arrows through both boundary states and iterating composed arrows. Follow first contradiction path recursively. Offer cuts excluding each lift state or all observed occurrences of its arrow. In either branch minimize distinct losses, then occurrence losses, then offer order, repeating to closure. Independently check conflicts and winning endpoints. If trim cannot finish, report unresolved and withhold pass. Missing provenance is UNCLEAR.

Count sets of (body,clock,body,clock) per 1027 cells, with occurrence counts separate. Truth is exact normalized source equality, including chance and transitive equalities. Separately count direct planted-window membership and survival of detected planted ties. Precision = true / detected, retention = retained true / baseline true. Empty precision and retention undefined, empty cases cannot win. Positive gain requires strict increase. Report false left and true lost. TOOL requires gain in ≥18/24 plants, median true retention ≥90%, and one-sided paired p ≤ .05 for mean packet precision gain. If the criterion fails, report no demonstrated improvement under this rule. Controls descriptive. No recovery gate.

Use 399 independent draws per packet, counter-seeded by master and stage. Within each set of identical covering window IDs uniformly permute the distinct candidate pairs across the actual deletion histories. This preserves the number dropped in each window at every step including overlap and zero-unique cuts. Condition on actual margin survivors for the conflict test. For raw comparisons permute from raw, carrying all subsequent cuts along. Compare same-index null means against actual, inclusive plus-one tail /400. No selection across contrasts. Check the null with exact stratum expectations.

Duplicated code stays on its reported units ([F2240-29](../gather/GATHER_2240.md)). For 1,931,508 symbols from 604,532 C lines, pdup counted 6,620 maximal parameterized matches at threshold 150 and 537,928 at 30. These are whole maximal matches in a mixed alphabet. They supply no aligned-position error rate.

### Follow-up 1 — independent audit and exact conditional tail

Fixed 2026-12-11T22:02:25Z while the primary run was in progress. For all 48 arms independently rebuild the text from corpus offsets and fork corrections, regenerate the physical emissions by a circular deck, and check detector maximality with previous-occurrence distances. Verify the pair sets and counts for every recorded deletion. Check the Monte Carlo decision by exact hypergeometric convolution within covering-ID strata, summing the packet precision changes with their individual denominators. Bound the exact tail by rounding each packet's excess retained truths divided by its denominator down and up at 1e-6 resolution or finer if enumeration is large. Check all three contrasts, retaining the original decision. Separate the same-alignment and composed cuts, and mark how many apparent improvements would still occur if scoring direct membership alone. No extra acceptance route.

### Follow-up 2 — equal-length contiguous controls and replication

Fixed 2026-12-11T22:04:39Z after observing 8/24 positive changes and 59 unique losses. A uniformly scattered deletion can overstate the benefit of any endpoint trim. On the primary 24 enumerate all contiguous placements of each observed final width within its margin window. Weight window placements uniformly and condition on the observed distinct retained size per alignment. Use bitset union dynamic programming and convolve retained error counts. Compare the same mean precision gain and check exact enumeration against brute force for small groups. This controls for locality without requiring the random placements to solve conflicts.

Replicate the conflict comparison on 240 fresh full-copy plants with masters 46200001–46200240 (alternating EN/FI), same source/key acceptance with unprojected twin, no control detection needed. Use the same native detector checked against the distance implementation, same cuts with independent replay. Record changes in precision and direct membership, stage losses, frequency of ≥23 unique drops, and fractions of removed pairs false, especially among those large cuts. Compare both the original conditional null and contiguous null by an inclusive plus-one tail of 9999 packet-paired draws sampled from their exact count distributions for the mean precision increase (random.Random strings W461-rep/incidence and W461-rep/contiguous). Require both p ≤ .025 for replicated evidence beyond endpoint locality. Check the original descriptive thresholds at 180/240 and 90%. No change to primary verdict. If a repair has no nonempty offer, retain that failure in denominators and exclude from completed-case gain summaries. Cap per-alignment contiguous DP at 200000 distinct intermediate unions, count any overflow as unknown for that null and withhold a replicated claim.

### Follow-up 3 — where the contradiction comes from

Fixed 2026-12-11T22:07:26Z. For all conflict steps on the 24+240 full projections, separate the premise that fails from the endpoint actually cut. For a same-alignment clash examine both clocks and their closed aligned interval in the source. If the two clocks are true, distinguish an intervening retained error from an error only in an uncovered gap. Also count wholly true alignment unions. For a composed clash collect every referenced span recursively and count source errors there. If all those spans are true, or a clashing interval is entirely equal, stop to diagnose a replay inconsistency. Check whether each nonempty unique cut removes any false ties, only false ties or only true ties, and how many cuts merely remove duplicate support. Compare before, after direct conflicts and after composition, keeping the per-packet count as the unit. This is a mechanism audit, no new hypothesis test. Find the first synthetic witness in master order for each observed failure mode.

### Follow-up 4 — condition on the size of the loss

Fixed 2026-12-11T22:09:25Z after partial replication showed few ≥23 cuts. Screen 2400 fresh paired-key full projections in two 1200-packet shards, masters 46300001–46302400 in increasing blocks, same EN/FI alternation, key acceptance and unprojected twin as above. No detector selection by truth. Limit each shard to 2400 elapsed seconds at packet boundaries, retaining any shortfall as UNKNOWN. For efficiency omit the longest-span enumeration on subspans of verified bijective hits and compute only the first sorted clash. Check the optimized path against every primary and replication end count and step tally where applicable, and independently adjudicate each conflict in selected fresh cases. Verify detection by predecessor gaps. Preserve compact integer counts for every draw.

One focal band of 18–28 distinct drops inclusive (within five of 23), with nested descriptions for exactly 23, a margin count within 20% of 269 (216–322), and strictly more composed than direct losses (archived split 17 and 6). No search over bands. Report false among dropped, false remaining, positive/negative changes, precision and direct retention. Tally packets compatible with the near-perfect correction interpretation, defined here as ≥90% of removed pairs false AND ≤1 false left. Count also the cases with enough baseline errors to permit that degree of selectivity. Compare mean gain in the focal band against the same contiguous control (9999 draws with the replication seed and an independent fresh packet set), descriptive only. No Eye prediction or new acceptance route. If a null is capped, report the count. No extrapolation from sparse subsets.

### Follow-up 5 — key reuse sensitivity

Fixed 2026-12-11T22:11:51Z. An audit of the +100000 key retry spacing found that three primary retry keys recur in the 240 replication (masters 46200003, 46200006 and 46200021). Source seeds differ and every packet within a cohort has a distinct key, but cross-cohort claims need this caveat. Keep all frozen results. Recalculate both replication nulls and the band descriptive counts on the subsets with key masters unused by any earlier accepted cohort. Also tabulate overlap with earlier rejected key attempts. No regrading or further key draws. Use the same Monte Carlo seeds, keeping original order of count distributions on disk for this sensitivity.

### Follow-up 6 — controlled errors inside copies

Fixed 2026-12-11T22:15:44Z. Clean projections put most detector errors outside the copied spans. To challenge that assumption, use 648 independent source/key sets (36 per original span, equal languages), each with an unedited full projection plus four single-site alternatives. Master = 47000001 + 36 × zero-based span + repetition, EN for even repetition, FI for odd. Edit the left body, alternating nearer end by blocks of two repetitions. Mark one tie at depth 4–6 from that end and another within two positions of the middle (floor of (width−1)/2). Use the nearest nonspace within each stated band, breaking center ties toward lower clocks. If either band has no letter resample the source. For each marked tie separately change the source letter to a uniformly chosen different letter (same future state), or to a space (potentially different future state). The 2 locations × 2 edit types are the entire menu. Use Random('W461/edit/<master>/<offset>') for replacement letters. Require common inventory, openings and no doubles in all five and the unprojected twin. Use master + 10000000 × attempt for retries in each stream independently. No conditioning on hits. Verify directly by decryption, graph projection and the distance detector. One targeted pair per packet per variant, even when the edited site breaks additional incident pairs. Tabulate collateral separately and stratify by whether only one direct pair changed.

For each marked tie count raw recovery, margin survival, direct and composed drops, final survival, also on the corresponding clean packet. Report decreases due to a lost detection separately from actual repair. Use the same frozen repair and replay each observed clash on the marked alignment or involving a marked span. Given presence after margin, compute the exact probability of dropping the marked tie under uniformly placed contiguous final widths conditional on retained count on its alignment. Sum independent Bernoulli losses within each variant by convolution. Four one-sided tests of excess marked-error removal, Bonferroni .0125 each. Keep failed repairs as unknowns and withhold a claim for a cell with an unresolved marked case. Cap the placement DP as above. Use two 324-set shards with 1500 elapsed seconds per shard at set boundaries. Post-primary stress test only.

### Follow-up 7 — check the unit of random removal and separate endpoint effects

Fixed 2026-12-11T22:19:11Z. The primary null keeps exact distinct counts by preserving overlaps. As a sensitivity, permute all positions independently within each window without stratification. Make 399 independent shuffled deletion histories per primary packet and initial stage with Random('W461/occ/<master>/<stage>/<window index>'), indexing from zero. Keep the actual number of occurrences cut in each window at every step, then deduplicate. Report distinct-count drift, mean gain and inclusive tail on the primary plants. This does not replace the exact distinct-count test. For a version preserving the total number of distinct losses while sampling uniformly inside a window, assign each newly lost tie to the first changed window losing it that step. Draw its replacement uniformly from still-available distinct candidates of that window at the start of the contrast. If a later quota becomes impossible, restart that draw (cap 10000 attempts, record any failure). Use 399 draws with Random('W461/quota/<master>') on the margin-to-final contrast. Report results as a sensitivity to how shared candidates are assigned.

On the 240 replication packets separately assess margin to direct and direct to final with the contiguous placement control for each stage, using the same 9999-draw rule, two one-sided upper tests with .025 cutoffs. Also condition on the complete alignment union size at the direct stage while comparing the final outcome. For each window place the direct span uniformly within its margin and its final span uniformly within that direct span, then condition jointly on both observed alignment union sizes. Count exact nested placements by DP. Retain the same 200000-state cap per alignment, report incomplete cases, and use the joint-stage comparison as a descriptive check. No new pass for the original test.

### Follow-up 8 — complete the capped control independently

Fixed 2026-12-11T22:26:49Z. The original contiguous DP capped for 46300832. Its 22 losses and source counts are known. Only the conditional reference distribution was unresolved. Sweep left clocks in order per alignment, counting placements by unstarted windows, furthest active right endpoint, cumulative size and cumulative errors. Require agreement with all 46 available band distributions before using this route to supplement the capped result. Retain the original receipt unchanged. Bound sweep states per clock at 500000. Independently bracket the inclusive paired tail with the missing packet assigned minimum and maximum possible retained errors (0 and its margin count). Same 9999 draws and W461-rep/contiguous seed, sorted integer counts. No altered primary test.

### Follow-up 9 — validate the same-alignment effect separately

Fixed 2026-12-11T22:42:11Z after the replication stage comparison found a small positive difference for direct cuts (p=.0037). Test that stage alone in 1200 additional independent full projections, alternating EN and FI, masters 48000001–48001200 and +10000000 key retry spacing to avoid prior accepted keys. Same paired acceptance as the original. Stop before chart composition by design. Check detector by predecessor distances and independently replay all direct offers. Require the bitmask and clock sweep laws to agree when both finish, accepting either exact enumerator when the other caps. Compare mean direct precision gain against contiguous placement with the fixed 9999-draw rule, seed W461-rep/contiguous, ascending retained-error counts. Require positive excess and p ≤ .05, one contrast. Report count of improving packets and absolute effect size even if it passes. A stage-only result cannot pass the original full-trim decision. Limit 720 elapsed seconds at packet boundaries, withhold validation if incomplete.

### Follow-up 10 — check the small stage effect

Fixed 2026-12-11T22:47:07Z. Apply the existing exact convolution brackets at 10⁻⁶ resolution to all 1200 direct-stage laws, with no Monte Carlo. Report how many laws have more than one possible retained error count and the numbers above, equal to or below their own null expectations. An upper bound ≤ .05 independently confirms the stage-only tail. No new test or recovery claim.

### Follow-up 11 — replay the marked-error tails

Fixed 2026-12-11T22:47:45Z. Independently reconstruct all four conditional tails using integer polynomial multiplication. For every marked error having positive removal probability and the first zero-probability margin survivor per window ID and variant, regenerate the source and recompute detection by predecessor gaps. Check its removal probability using the independent sweep counting only the marked clock as an error. Verify the source perturbation and each observed stage of survival, and withhold the stress-test finding on any discrepancy. No new contrasts. Limit this audit to 900 seconds per half of the source set.

## What was run

Run from the root with Python 3.9.6, standard library and local clang++ C++17. Scripts live in `scripts/work/W461/`. In order, use `python3 -B` with that prefix on `run.py`, `audit.py`, `replicate.py`, `diagnose.py endpoints`, `diagnose.py`, `band.py 0`, `band.py 1`, `band.py summary` and `sensitivity.py`. Run each numbered shard separately. Both shards use the same local build directory, so start them sequentially for reproduction. At most two compute processes ran together. The original detector compiled successfully despite an xcrun cache warning. The generated libraries under `generated/work_W461/` are needed transiently.

[source.py](../../scripts/work/W461/source.py) loads named definitions by AST to avoid SAT dependencies and campaign imports. The 16-site permutation loop uses ordinary zip on equal-length samples for Python 3.9. Input code and book hashes, reconstructed spans and pooled counts are in [summary.json](../../results/work/W461/summary.json). The key retry rule advanced three of 24 primary masters once. The historical 30 repairs cost 6 unique pairs on the same alignment and 17 in composed charts. Reversing all occurrence lists checked each unique difference and recovered the original widths. The archived final 281 occurrences represent 246 distinct pairs. This is purely a geometry check.

[replay.py](../../scripts/work/W461/replay.py) compares literal ordered pairs exhaustively for the direct clash and merges explicit vertex sets with a forest path for composition. It checks recursive evidence, every proposed endpoint choice, tie breaking, step cuts and termination against the historical implementation. [audit.py](../../scripts/work/W461/audit.py) separately reconstructed passages and fork corrections, pushed the projection through a graph traversal, used circular array indexing for the physical emissions, and checked counts. [distance.cpp](../../scripts/work/W461/distance.cpp) advances the earliest compatible start when two predecessor distances disagree and the nearer predecessor is still inside the span. It matched the archived detector on ten planted smoke tests and on all primary arms. The historical Python scan also matched on all 48. Controls with no detections have no precision, including when both counts are zero.

Use the same command prefix for the remaining scripts below. Runtime is measured elapsed seconds within each script, rounded. Some runs overlapped. All seeds, conditional rules and counts are specified above. The only other local modules are source.py and replay.py, with distance.cpp compiled by audit.py.

| Script and arguments | Scope | Seconds |
|---|---|---:|
| run.py | 24 plants + 24 twins, 399 draws per contrast | 130.5 |
| audit.py | 48 replays and exact probability bounds | 563.7 |
| replicate.py | 240 full repairs, two 9,999-draw controls | 323.5 |
| diagnose.py endpoints / diagnose.py | 24 contiguous laws / 264 conflict replays | 0.94 / 172.3 |
| band.py 0 / 1 | 1,200 projections per shard | 723.1 / 766.8 |
| band.py summary / sensitivity.py | focal band and key overlap | under 4 combined |
| interior.py 0 / 1 | 324 sets of five per shard | 790.1 / 1,248.7 |
| interior.py summary | four marked-error tests | under 1 |
| units.py / units.py stages | 24 packet sensitivities / 240 stage comparisons | 16.6 / 133.4 |
| sweep.py | independent 47-case enumeration | 191.8 |
| direct.py / check_direct.py | 1,200 direct-only trials / exact probability bounds | 82.3 / 71.1 |
| edit_check.py 0 / 1 / summary | 68 and 136 sweeps / exact four-tail replay | 85.2 / 226.1 / under 1 |

The 23 JSON receipts total 937,786 bytes, largest 268,637. Source pins, script syntax, links, packet and draw counts passed local checks. The staged budget check saw zero staged files. Temporary compiled libraries were removed.

## Results

### Primary paired test

Across 24 projected packets each with 1,027 cells, 352 maximal windows were detected. Each position pair counts once per packet even when windows overlap. The direct column counts membership in the original 365 planted alignments per packet. The true column includes equalities outside those spans.

| Stage | Occurrences | Distinct | Mean distinct per 1,027 | True | Direct | False | Pooled precision | Direct recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw | 11,436 | 8,609 | 358.71 | 7,823 | 7,513 | 786 | 90.870% | 85.76% |
| Margin | 8,620 | 6,609 | 275.38 | 6,448 | 6,311 | 161 | 97.564% | 72.04% |
| Final | 8,306 | 6,550 | 272.92 | 6,411 | 6,274 | 139 | 97.878% | 71.62% |

The margin removed 625 false and 1,375 true pairs. Repair then removed 22 false and 37 true, all 37 directly planted. This eliminated only 13.66% of the errors surviving the margin. The same eight packets had zero errors before and after repair. Precision improved in 3/12 EN and 5/12 FI, with 16 ties and no decreases. Scoring direct membership instead gives the same 8 wins. The 100% median conflict retention reflects many unchanged packets. Pooled retention was 6,411/6,448 true and 6,274/6,311 direct. Raw to final missed 90% median retention even though all 24 improved in precision.

| Contrast | Mean gain, percentage points | Median true retention | Median direct retention | Mean null gain, points (399) | Inclusive p |
|---|---:|---:|---:|---:|---:|
| Margin to final, primary | +0.272 | 100% | 100% | +0.183 | .005 |
| Raw to margin | +6.525 | 81.82% | 83.56% | +2.660 | .0025 |
| Raw to final | +6.797 | 81.43% | 83.17% | +2.926 | .0025 |

The code samples each contrast’s retained slots directly from the appropriate strata. This is the marginal distribution of permuting deletion histories. The two raw comparisons share seeds but are not analyzed as a joint path.

The 24 unprojected twins gave two hits, both English. Masters 46100009 and 46100021 gave 24 and 31 distinct pairs, 9 and 8 true. Margins left 16 and 23 pairs with six true each. No conflict changed either. Direct planted counts were zero throughout. That is 55 raw and 39 final across 24, or 2.292 and 1.625 pairs per 1,027 respectively. Naturally repeated passages and chance equalities are allowed. See [plants](../../results/work/W461/plant.json) and [controls](../../results/work/W461/control.json) for each packet, deletion, strata and all draw counts.

### Follow-ups 1–2

The [independent audit](../../results/work/W461/audit.json) brackets the conditional primary tail at .00022069–.00022246. One of 399 random draws reached the observed gain, explaining the coarse .005 plus-one estimate. Both raw comparisons have exact upper bounds below 2 × 10⁻¹⁹⁸ under scattered removal only. For each coverage stratum of size n, t true, k kept, the number of placements keeping f false is C(n−t,f) C(t,k−f). Integer convolution keeps the denominators of packet precision separate. Rounding nonnegative excess false counts down after scaling each denominator group by 10⁶, then allowing one unit of slack per nonconstant group, brackets the inclusive upper precision tail. This randomness concerns deletion slots conditional on detections. It does not sample the population of possible messages.

Under [contiguous placement](../../results/work/W461/endpoints.json), the primary expected gain was +0.318 points, exceeding +0.272 observed. The inclusive tail lies between .9165 and .9240. All 248 small alignment checks matched brute force. This control keeps each final span length and each alignment's distinct count, allowing the split between left and right cuts to vary. It does not preserve the conflict history or guarantee a consistent final chart.

In the [240-packet replication](../../results/work/W461/replicate_summary.json), all repairs finished. There were 58 gains (27 EN, 31 FI), 16 losses and 166 unchanged. Median true retention was 100%. Direct precision improved in 60. The mean gain of +0.2493 points exceeded the scattered null (+0.1608, p=.0001) but was close to contiguous placement (+0.2436, p=.2753). The required two-null replication failed. The largest intermediate enumeration held 8,266 unions. All 2,463 small checks passed. There were 77 error-free margin packets and 82 after repair. Among the five losing ≥23 pairs, 17/162 dropped pairs were false and 78 errors remained. [Individual packets and exact conditional distributions](../../results/work/W461/replicate.json)

### Follow-up 3

[Every conflict and first witnesses](../../results/work/W461/diagnose.json) were checked using the same ordered repair with a faster first-clash finder. All 264 sets agreed on final counts and step totals. The 22 primary and 187 replication direct clashes each had at least one unequal source pair at a clashing clock. This is empirical. Equality throughout the closed interval would make the chart fixed because equal letters advance both decks by the same permutation. If comparisons skip an interval, the chart can change inside the gap. None of these direct clashes needed that explanation.

| Cohort and step | Steps | Duplicate support only | All lost pairs true | Mixed losses | All lost pairs false | True lost | False lost | False left |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 direct | 22 | 0 | 8 | 0 | 14 | 26 | 21 | 140 |
| 24 composed | 122 | 110 | 11 | 0 | 1 | 11 | 1 | 139 |
| 240 direct | 187 | 0 | 70 | 8 | 109 | 106 | 183 | 1,054 |
| 240 composed | 1,259 | 1,067 | 180 | 0 | 12 | 180 | 12 | 1,042 |

Each composed proof referenced at least one span containing a real mismatch. Yet the composed step reduced precision in 17 replication packets and increased it in seven. In master 46200003 the +10 alignment between bodies 1 and 2 (zero-based) clashed at clocks 62 and 88. The source disagreed at 86–88 inside that interval. Cutting 61 and 62 cost two distinct pairs, both true. In 46200004, composed step 39 referenced five spans with 11 distinct errors, yet its one unique loss (4,73,7,85) was true. A contradiction identifies a bad premise somewhere in a set. Minimizing the size of the cut alone can preserve the error.

### Follow-ups 4–5

All [first 1,200](../../results/work/W461/band0.json) and [second 1,200](../../results/work/W461/band1.json) repairs finished. Only 47/2,400 lost 18–28 distinct pairs. Of their 1,025 losses, 149 were false (14.54%), 876 were true and 791 were direct planted ties. The median fraction of deleted pairs that were false was 7.69%. The final set still had 482 errors. Nine packets had enough initial errors for ≥90% of deletions to be false, and only three could also have ≤1 error left given the count removed. One achieved ≥90% selectivity. None had ≤1 error left. The following subsets overlap. [Band statistics](../../results/work/W461/band_summary.json)

| Within the 18–28 band | Packets | Improved | Worse | Dropped false / dropped | Errors left |
|---|---:|---:|---:|---:|---:|
| All | 47 | 33 | 14 | 149 / 1,025 | 482 |
| Exactly 23 losses | 4 | 4 | 0 | 27 / 92 | 42 |
| Margin count 216–322 | 20 | 12 | 8 | 52 / 436 | 139 |
| Composed losses exceed direct | 40 | 27 | 13 | 87 / 876 | 356 |
| Both size and composition | 17 | 10 | 7 | 28 / 371 | 120 |

The four exact-23 packets (masters 46300180, 46301047, 46301505, 46301836) dropped 5, 6, 15 and 1 false pairs respectively. They retained 2, 10, 23 and 7 errors. Even the nearest by size, 271 down to 248, dropped 18 true pairs. One band packet hit the separate conditional enumeration cap, reported below.

[Key sensitivity](../../results/work/W461/sensitivity.json) left 237 replication packets after excluding three keys accepted in the primary cohort. The result was 57 gains, 15 losses, mean +0.244 points and p=.0001 scattered, .2692 contiguous. Seventeen of the 2,400 band-screen keys were also accepted in a prior cohort. None entered the 47 selected cases. No accepted key repeated within a cohort or matched a prior rejected key master in these checks.

### Follow-ups 6 and 11

All 648 sets of five completed. Each row below tracks one intentionally false pair per set. A changed letter leaves the future deck sequence intact. Inserting a space applies the nonidentity move. Some edits affect multiple direct ties, and only the marked one is scored. The first loss mechanism is failure to detect the marked tie. The next is removal by the fixed margin. Only the two following columns count as injectivity repair.

| Edit | Raw hits | After margin | Direct drops | Composed drops | False left | Expected drops under contiguous placement | Upper p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Near end, letter | 394 | 372 | 33 | 1 | 338 | 15.58 | 1.48 × 10⁻¹⁵ |
| Near end, space | 347 | 269 | 24 | 3 | 242 | 18.02 | .00002096 |
| Center, letter | 413 | 404 | 18 | 9 | 377 | 4.93 | 8.97 × 10⁻²³ |
| Center, space | 324 | 283 | 20 | 8 | 255 | 11.59 | 4.10 × 10⁻¹¹ |

All four beat .0125, yet 89.96–93.32% of marked errors present after the margin survived. The clean counterparts gave 582 raw and margin hits in each location, with 580 near-end and 578 center ties remaining. Where exactly one direct tie changed, repair removed 8/64 and 6/42 near-end errors after the margin but only 0/41 and 1/19 center errors, in letter and space order. Much of the center finding involves overlapping constraints. This conditional test concerns one marked error per packet, whereas the primary comparison scores all distinct pairs.

The [stress summary](../../results/work/W461/edit_summary.json) records 7,097 marked-alignment conflict checks. [Shard 0](../../results/work/W461/edit0.json) and [shard 1](../../results/work/W461/edit1.json) store master, retries, offsets and number of incident ties, followed by clean and four edited records in menu order. Each record gives hit count, checks and marked outcomes. Codes 0–4 respectively mean absent, margin loss, direct loss, composed loss and retained. The accompanying numerator and denominator count contiguous placements dropping the mark and all permitted placements. There were no placement caps.

The [second probability calculation](../../results/work/W461/edit_check.json) packs the independent Bernoulli factors into a single integer product with enough bits per coefficient to prevent carries. It reproduced every reported tail. Clock sweeps agreed on all 132 cases with a positive chance of removal and 72 zero-probability checks. Only 29, 28, 28 and 31 cases respectively allowed both outcomes under the conditional null. These arms share source and key within a set, and their p-values are not combined.

### Follow-up 7

[Removal-unit sensitivities](../../results/work/W461/units.json) agreed on the direction for scattered deletions. Independent within-window occurrence sampling retained 6,532–6,550 distinct pairs, averaging 6,540.20 versus the actual 6,550. Mean null gain was +0.1940 points, p=.005. Assigning unique losses to windows and sampling distinct replacements held 6,550 exactly, with no restarts, +0.0610 points and p=.0025. The primary conditioning keeps overlap signatures intact and gives an intermediate expectation.

[Stage-specific contiguous controls](../../results/work/W461/stages.json) on the 240 packets gave the following. All 240 completed each contrast. For the joint comparison, each nested placement keeps the observed distinct count after each of the two repair stages. There were 790 brute-force checks of the nested counts and 813 for each single stage.

| Contrast | Observed gain, points | Expected gain, points | Upper p |
|---|---:|---:|---:|
| Margin to direct | +0.24057 | +0.22391 | .0037 |
| Direct to final | +0.00871 | +0.02452 | .9999 |
| Margin to final, nested | +0.24928 | +0.25507 | .8007 |

Only direct repair cleared .025. The excess over matched contiguous trimming was 0.01667 percentage points. This test conditions on the windows the algorithm shortened and on the amount of shortening. It asks which part of each span was retained.

### Follow-up 8

The [independent sweep](../../results/work/W461/sweep.json) for the 47 packets in the loss band matched all 46 completed distributions and counted the capped master 46300832 with 4–12 retained errors possible under the placement null. The sweep peaked at 11,600 states. A first launch referenced a missing alignment helper and stopped before the first distribution. The corrected inline triple is (left body, right body, displacement). The actual mean gain across all 47 was +0.7391 points, versus +1.0604 points for the contiguous null. All 9,999 draws matched or exceeded it (p=1). Even forcing the missing packet to either error extreme before substituting the sweep result gave p=1. The original enumeration limit did not affect this conclusion.

### Follow-ups 9–10

The [fresh same-alignment test](../../results/work/W461/direct.json) completed 1,200 packets. All 375 changed cases agreed between the bitset and sweep enumerators. There were 819 direct steps, 320 improved packets, 55 worse and 825 unchanged. The cuts removed 868 false and 482 true ties (421 directly planted) and left 4,699 false. Median true retention was 100%.

The mean gain was +0.23979 points versus +0.23261 for contiguous placements (p=.0029). The independently [bounded tail](../../results/work/W461/direct_tail.json) is .0022075–.0022225. Of 1,200 packets, only 80 had a nonconstant reference error count, 47 better than expectation and 33 worse. Thus direct repair did choose slightly better endpoints in this experiment, with just 0.00718 percentage points of excess gain. This stage-only result leaves chart consistency untested and does not qualify the full procedure.

## Limits

The joint screen failed on the 18-win requirement. The mixed verdict reflects evidence of selective removal alongside low coverage of errors and a weak overall comparison against contiguous cuts. The historical 90.97% precision applies to untrimmed detections under a particular source and key law. Applying its complement to the 246 retained pairs confounds the population being scored with the number already removed. Neither that calculation nor this experiment labels any Eye pair.

All frequencies are conditional on Separator16, its reader prior, the two folded Kalevala editions, the opening tree, the copy projection and detector. Membership is direct alignment in a projected span. An unmarked equality may arise by transitivity or coincidence. Repeated passages and overlapping pairs are dependent. The randomization tails condition on the observed detections and deletion budgets. They quantify selection among eligible cuts, not the probability of a cipher family. No actual Eye ciphertext was processed, no plaintext was selected for reading, and no unknown key was fitted. The targeted checks, stress test, large-loss screen and fresh stage validation exhaust the proposed calibration within this model. More draws under the same law cannot identify the real errors.

## Next

- Test transfer to a different supplied-key deck with per-letter moves on 240 paired projections, retaining both contiguous controls (about 15–25 CPU minutes).
- For disconnected same-alignment spans, compare separate charts against the union assumption on 24 fresh packets with a known intervening edit (about 5 CPU minutes).

WORK_SUMMARY id=W461 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=55
