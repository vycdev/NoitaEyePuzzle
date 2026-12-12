# W568 — Test three-panel collisions beyond pairwise overlap (Codex worker, GPT-6, 2026-12-12 21:20:55–21:38:03 UTC)

## Result

The 17 eligible clocks contained eight pair matches and no three-way matches. Six matches came from E4 and E5 alone.
Both upper tails were 1. The prescribed controls passed with 24/24 detections and 0/24 false calls.
Even two three-way matches, the maximum at this pair count, would have given a conditional tail of .339.
Only two three-way matches occur anywhere on these common clocks from 24 onward. Both lie inside the excluded atlas in the first group.
This screen finds no excess simultaneous agreement. It cannot rule out a shared source or identify the cipher.

## Test as fixed before running

Before scoring, I read the Batch 27 rules, W424 registration schema, W427 and W493, and searched notes/IDEAS.md and data/research-map.json for I2304-7, triple agreements/equalities and three-way agreement/collision terms. The earlier anomaly scan reports 37/240 post-divergence agreements and a rejoin. W427 and W493 treat pooled counts and sensitivity to the atlas. I found no exact three-way upper tail at fixed pair count on this mask. All panels and prior results are exposed. The new comparison is exploratory.

Use Batch 27 E, independently reconstruct physical triangles and reconcile CSV with W424 helpers and corpus.py. Check the 36 W424 registered prefix depths against the readings. Maximize the sum of minimum within-triple registered depths over disjoint unordered triples of panels, breaking ties lexicographically in E order. Selection is a function of registration alone, identical in every replicate. Remove [0,24) and the union A of both legs of all 18 ATLAS.json pairs on any of the three legs, stopping at the shortest body. Split retained clocks at gaps and triple boundaries. Pool the counts of three-equal clocks T and matching unordered pairs P (three per all-equal). Record pair lists and their intersections independently.

Use integer path counts on the five partitions with running P,T. At each run start draw three uniform independent ranks from 83. For later steps forbid each immediate repeat and weight distinct fresh classes by falling factorials outside the old values. Compute Pr(T≥observed | P=observed) exactly. Verify every joint count through length 3 for q=3,4,5 by exhaustive enumeration and replay decisive counts by a separate calculation. For P<6 give the attainable maximum and missing two-triple support.

Second endpoint is unconditional pooled T against N, 999 independent accepted within-panel multiset shuffles of all unlocked cells together per panel fixing [0,24) and A and rejecting adjacent doubles including joins. Inclusive plus-one upper rank. One fixed menu, both tails must pass Holm .05 over two and both triples must contribute T. Otherwise NOTHING if calibrated, UNCLEAR on failed controls, incomplete runs or unresolved discrepancies. No source-law or recovery inference.

Before Eye scoring use 24 matched pairs of synthetic packets retaining real heads and A. Place two nonadjacent all-equal clocks per triple in positives versus six pair-only clocks per triple cycling through the three pairs twice in negatives. Choose six nonadjacent eligible clocks uniformly by rejection when feasible, first and last of sorted six for positives. Fill all other eligible clocks with three distinct ranks and enforce no doubles throughout, including locks. Use 199 N per packet and identical rule, require ≥18/24 positives and ≤2/24 negatives. Use Python Random seeded by big-endian SHA256(W568|arm|case), zero-based cases, recording draw order in code. No fitted key, language test or gate.

Geometry check before scoring or planting found 6 and 11 clocks, with at most 3 and 6 mutually isolated. For the six-clock group use all six for negatives and the first and last for positives. Isolation applies to three-way plants. Pair-only ties on adjacent clocks always change pair. No scoring change.

### Follow-up 1 — What support survives conditioning?

Fixed after seeing pooled (8,0) and per-group P=(1,7). Independent CSV-only replay uses registration edges as connected components, published atlas table coordinates instead of JSON and clock sets per rank. Check the joint support in three steps. First compute exact conditional probabilities for T=0,1,2 at P=8 and the chance both groups hit, then condition instead on the split 1,7. Second upper-bound each group's possible T under N by the intersection of its three free bags, with multiplicity. Seek constructive legal witnesses at these bounds, also at pooled P=8 with 1+1 ties and with the original split. Verify each by direct locked-cell and multiset checks. A failed search is unknown. Third, quantify mask dependence with a fixed census on all common clocks ≥24, split by number of covered legs (0–3), listing every triple hit, plus the same counts after removing the initial contiguous eligible run. No offset or panel search. These are descriptive checks of support and attribution, no additional significance calls.

### Follow-up 2 — Exact N and attainable decisions

At P=8 even the maximal T=2 has conditional tail .339. Before extending the calculation, fix these diagnostics. Enumerate all (P,T) cells and derive the decision frontier assuming the best possible N tail, then using the population N tail, imposing support in both groups. Compute the exact N distribution of T by counting legal distinct strings per panel with triple-hit labels pinned. Use factorial moments and inclusion-exclusion for coincident hit events, with independent enumeration on small locked multisets and comparison against 100,000 independent accepted N draws on the six relevant panels (SHA arm checkN, case 0, order E, independent of primary). Compare probabilities of ≥1 hit in each single group against two-sided binomial 99.9% ranges or equivalent exact tails. Count independent draws with replacement. This checks implementation only. Establish whether any outcome on the observed bags could pass, with verified witnesses for the lowest feasible P if possible. Separately assess which P could ever pass on 17 clocks with unrestricted rank multiplicities. Report sensitivity to enforcing registered first mismatches at clock 24 under the chain reference by dropping forced-distinct clocks or restricting initial states as applicable. Keep the primary rule and verdict fixed.

### Follow-up 3 — Conditioning the multiset null itself

No primary N draw reached P=8. To distinguish an artifact of the uniform restart law from a genuine limitation of conditioning, estimate the distribution under N given exactly eight pair matches. Fix strata T=0,1,2, split the last by both groups contributing versus only one. Sample 100,000 proposals per stratum with SHA arms pins0, pins1, pins2single, pins2both and case 0. Choose counts of triple and pair types across groups in proportion to the number of placements times the product of unrestricted copy choices divided by the falling factorial for each leg's pinned slots. Assign locations uniformly and draw matching ranks with replacement weighted by their initial copy products. Correct for reuse by rejection as copies run out. Fill every unassigned unlocked location uniformly without replacement, reject illegal joins/doubles or unplanned ties. Count only the six relevant bodies, since other panels cancel. Use exact proposal weights, estimate masses by acceptance, report simultaneous ≥99% intervals from Bonferroni two-sided binomial inversion and worst-case ratios. Validate on an exhaustive small locked example with legal and illegal joins, compare exact no-join moments of tie counts on the real bags where feasible. This is diagnostic only. Ask whether two hits would still miss .05 if the two models were combined by conditioning N on P. Ambiguous intervals stay unresolved.

Follow-up 3 validation fixed before the no-join calculation. Compute the full joint P,T law by polynomial expansion over per-name occurrence capacities without no-double rejection, independently of pin sampling. Require all four unrestricted marked estimates to contain the analytic masses in simultaneous 99.9% Bonferroni binomial intervals. Replay the transform against exhaustive legal-size toy permutations with joins ignored. Use only the six contributing bag sizes. This checks marked sampling on a tractable relaxation.

### Follow-up 4 — Power with the observed margins and incidental pairs

The required four-hit positive cannot occur on these bags. Fix two more realistic positive laws, N conditional on exactly (1,1) or (2,1) three-way matches by group. Generate 10,000 independent accepted packets each, keeping all incidental pair matches. Sample each group independently by forcing uniformly chosen eligible positions and available shared names weighted by copy products, then uniform residual shuffles, rejecting any doubles or extra three-way ties. Require legal fixed heads and masks. Check acceptance against exact masses from Follow-up 2. Compare the population rule with 199-draw N calls on the first 24 positives of each type and 24 matched negatives per type at identical per-group P, T=0, using the pin law for conditional negatives. Preserve all margins. Report empirical power with 95% Wilson intervals and the mechanism for misses, no new eligibility criterion. Set a ceiling of 100,000 attempts per matched negative group. If proposals exceed this, report that diagnostic UNKNOWN. Arms dose1 and dose2 for positives, counter1 and counter2 by case for negatives, then doseN1/2 and counterN1/2 by case for N. In parallel derive exact power of the chain endpoint on independent restarted streams conditioned on these same hit counts, and compute the minimum number of independent clocks or extra consecutive clocks required to admit any possible call at P=8,T=2 (best N), up to 163 total. Consider both extremes of run geometry at each length. These are sample-size calculations, no re-framing or added Eye tests.

Follow-up 4 correction during controls. The (2,1) positive can have P₁>6 if any additional agreement occurs. The first sampler stopped on an empty composition list. At T₁=0 only six pairs are possible on six clocks, so this is provably infeasible for the requested extra negative, not a capped draw. Retain every original positive and mark these exact per-group negatives impossible. For those rows only, additionally check a pooled-P control at split (6,P−6), using a separate fallback2 stream. Report separately. Reproduce earlier cases with the same seeds. Primary calibration is unchanged.

### Follow-up 5 — Is the length limit an artifact of splitting runs?

A single long run would ignore the compulsory group boundary. Fix an exact enumeration of all unordered run-length partitions of n=4 through 36 with at least two parts. For each n record the minimum and maximum attainable upper tail at P=8,T=2, with one triple in each group possible, and how many partitions could pass with ideal N. Each multi-run partition can assign its largest run to one group and the rest to the other, distributing the two pair-only ties among the leftover clocks. Restrict a second summary to partitions with at least four runs for comparison with the observed gaps. Check 17-clock calculations against direct path DP for every shape, also independently verify the IID curve by multinomial coefficients. This covers geometry only, not the untested values of an alternate mask.

### Follow-up 6 — Independent rare-event verification

A 100,000-packet check can verify the marginal rates but has almost no chance of observing T≥2. Before computing a second time, require an exact independent check of every numerator and denominator for the pinned multiset probabilities, including adjacent pins. Use inclusion-exclusion on prohibited equal neighbors by merging identical occurrences into blocks, distributing ordered blocks among free runs with exact lengths. Remove fixed boundary violations by subtraction. Cross-check unrestricted and constrained tiny examples by enumerating distinct multiset placements. Compare every legal completion count against Follow-up 2, using the separate CSV and atlas table loader. Reconstruct the population decision frontier from the independent partition replay and verify the stored witnesses. Any disagreement requires resolution before interpretation.

## What was run

From the repository root, prefix each filename below with `python3 -B scripts/work/W568/`, in table order. Python 3.9.6 standard library, no installs. Receipts under `results/work/W568/`. Timings are elapsed seconds of the completed invocations and can overlap.

| Script | Receipt stems | Seconds |
|---|---|---:|
| screen.py (imports exact.py) | law, positive, negative, eye | 20.53 |
| support.py | support | .07 |
| population.py | population | 55.77 |
| pins.py | pins | 101.13 |
| moments.py | moments | .55 |
| power.py | power | 67.06 |
| geometry.py | geometry | 33.51 |
| bonds.py | bonds | 4.76 |

The seed string uses the literal arm and decimal case with no spaces. In screen.py cases 0–23 share locations and fill streams across signs. Draw six second-group sites by rejection, fill the eligible sites in group and clock order, then fill remaining free cells in E order. For each of positive, negative and eye (case 0), shuffle in draw then E order, retrying each panel separately until legal. Independent panel rejection has the same accepted law as rejecting the full packet. All uses of A and the opening selector are external fixed coordinates, including in the controls. Neither model refinds passages on a surrogate. The primary simulation holds 24 head cells, so the first post-head glyph can change. Registered depths constrain selection only.

## Results

### Fixed comparison

The two carriers agreed on 1,036 physical trigrams. Discarding raw index 0 from each panel left 1,027 ranks. There were 840 unordered disjoint choices before the W424 prefix rule, a unique winner at 24+20 and one scored choice. The atlas covers 363 distinct cells. Free counts by panel were 49, 23, 33, 77, 84, 99, 43, 19, 21. Intersecting the three sets in each group left just 17 of 163 common clocks from 24 onward.

| Group | Runs, half-open | Matching pairs at body clocks | P | T |
|---|---|---|---:|---:|
| E1 W1 E2 | [24,28), [96,98) | E1/W1 at 96 | 1 | 0 |
| E4 W4 E5 | [24,32), [110,113) | E4/E5 at 24,25,26,28,29,30 and W4/E5 at 110 | 7 | 0 |

All other pair lists were empty. Every pair-set intersection within a group was empty. Both raw and adjusted upper tails equal 1. All 999 N draws had T=0. Their P counts at 0 through 4 were 506, 365, 103, 22 and 3. The known excess of ordinary matches is outside the decision rule. No text was generated or selected.

The path counter assigns ranks to a new column left to right. With d distinct old names and k new names in order of appearance, the fresh factor is (83−d) falling k. Each step has 82³ choices, each restart 83³. The total path count is 83¹² × 82³⁹. An independent implementation used inclusion-exclusion over three forbidden straight matches, enumerated partition sequences within runs and convolved the four laws. All 171 nonzero joint cells agreed. Exhaustive walks for the nine small alphabet/length settings covered 570,544 paths. The first toy counter accidentally counted one pair twice, caught at size one and corrected before the Eye run.

Both plant types had P=12. All 24 positives gave T=4, conditional .013830, N .005, both Holm-adjusted ≤.013830. All 24 rotating-pair negatives gave T=0 and both tails 1. These controls test sensitivity at a particular score, with synthetic free cells.

### Follow-up 1 — Support and mask attribution

CSV by rank, W424 edge closure and the published passage table independently reproduced the groups, masks and hits. In the table each entry gives clocks / P / T. Removing the first eligible run leaves only 2/1/0 and 3/1/0 in column zero and leaves all other columns unchanged.

| Group | 0 covered legs | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| First | 6/1/0 | 15/4/0 | 34/20/2 | 19/1/0 |
| Second | 11/7/0 | 4/0/0 | 31/6/0 | 43/4/0 |

The excluded hits at clocks 45 and 48 are both on the E1/W1 rejoin. There is no second-group hit even with A removed. At fixed individual pair totals a missing pair in each group makes any three-way match impossible. The pooled test permits that allocation to change.

| Restarted chain conditioning | Pr(T=0) | Pr(T=1) | Pr(T=2) | Pr(hit in both) |
|---|---:|---:|---:|---:|
| P=8 | .065866 | .595542 | .338592 | .163953 |
| P split 1,7 | .028738 | .594974 | .376288 | 0 |

Since 3T≤P, even the most favorable pooled outcome misses .05. Fixing the split rules out a first-group tie altogether. On the observed free multisets the shared ranks are 44 and 64 in the first group and 66 alone in the second, each usable once. Legal permutations in support.json attain both maxima, attain P=8 with one hit each at split 4,4, and attain the original split with one second-group hit. Combining groups is legal because the panels are disjoint.

### Follow-ups 2 and 6 — The decision boundary and exact shuffles

For a fixed set of forced matches the first exact method counts each distinct legal panel string once. It tracks names appearing on a boundary individually and groups the others by remaining multiplicity, remembering which name cannot repeat. Multiplying counts across panels and summing over k marked matches gives the count weighted by choose(T,k). Binomial inversion gives the exact law.

| T | Population probability under N |
|---:|---:|
| 0 | .998712274912 |
| 1 | .001287215317 |
| 2 | 5.09709023 × 10⁻⁷ |
| 3 | 6.13149652 × 10⁻¹¹ |

Small enumeration passed 300 cases. Independent shuffles produced 63 and 68 packets with a hit in the respective groups against expectations 64.28 and 64.54 (two-sided checks .939 and .699). A 100-draw timing diagnostic wrote to the same receipt, so the full 100,000-draw stream was regenerated and verified identical in counts.

The second method joins subsets of successive occurrences of each name into blocks with alternating sign. A placement with any adjacent equal occurrences cancels by inclusion-exclusion. It counts orders of blocks fitting each free run and subtracts forbidden endpoint placements recursively. This agreed on 384 small masks and all 165 panel counts across 55 pin configurations, including the denominators. It also checked nine certificates by restoring the free ranks and testing all locks, counts, joins and scores.

With ideal N significance and both groups contributing, the only passing joint scores on these 17 clocks are P=3T for T=2 through 11. Thus **one incidental pair-only hit suffices to spoil the call**. On the observed bags only (6,2) and (9,3) can pass. Their conditional tails are .028509 and .017815. Both are attainable by verified legal permutations. Forcing the first group's clock 24 to be all distinct as implied by the registered depths increases the tail at (8,2) to .381222. The corresponding ideal range shrinks to T=2 through 10.

### Follow-up 3 — Multiset shuffles conditioned on P=8

The sampler treats duplicate copies as labeled. For each specification of pair types and triple hits it weights locations, copy choices and permutations of the residual copies. Reusing an individual copy, introducing any extra match or breaking a join rejects the proposal. Each legal labeled packet has exactly one set of marks when all matches are required, so multiplying each stratum's weight by acceptance estimates its mass before the common legality normalization. That normalization cancels in the conditional ratios.

| Stratum | Accepted / 100,000 | Estimated conditional probability | Simultaneous 99% interval |
|---|---:|---:|---:|
| No hit | 1,779 | .1164 | .1038–.1303 |
| One hit | 2,687 | .7040 | .6784–.7285 |
| Two hits, either split | 991 single-group + 3,947 split, separate streams | .1796 | .1631–.1974 |
| Both groups hit | 3,947 | .1444 | .1316–.1584 |

Intervals propagate four Bonferroni binomial bounds. The last row is a subset of the previous row. The largest possible T still misses .05 under this combined model. The tiny example matched all 32 legal labeled placements of 216 over nine patterns. Without the double restriction the independent polynomial calculation assigns weight x−1 to each marked pair and x³y−3x+2 to an all-equal mark. Adding the unmarked term yields 1, x or x³y according to the column, so coefficients give exact P,T counts. Eleven toy cases and all four simultaneous checks passed. The relaxed two-hit probability was .1820.

### Follow-ups 4 and 5 — Incidental matches and sample size

| Forced T by group | Population calls / 10,000 | 95% Wilson | Restarted chain power at same T split | First 24 with 199 N |
|---|---:|---:|---:|---:|
| 1,1 | 6,164 | .607–.626 | .579 | 13 |
| 2,1 | 6,375 | .628–.647 | .600 | 13 |

All four acceptance checks were within one standard deviation of their exact waiting-time expectations. Every miss involved an incidental pair-only match. In the 199-shuffle subset every positive N rank was .005. All 41 exact-split and seven pooled-only negatives missed, with N rank 1. Seven stronger positives had P₁>6, making a pair-only match to that split impossible. The alternative controls kept pooled P and set P₁=6. No proposal cap was reached. The smaller detection rates show the limitation of the original clean plants. These secondary laws allow extra pairs and were never qualification criteria.

Across all 99,093 integer partitions into at least two runs from 4 through 36 clocks, no length below 35 could pass at (8,2), even given ideal N. All 296 configurations at 17 clocks gave .338506–.339146. At 35 clocks, 14,815/14,882 passed the chain cutoff, including 14,696/14,763 with at least four runs. At 36 all 17,976 passed. A single continuous chain crosses at 35, fully independent clocks at 36. Multinomial coefficients independently agreed for independent lengths through 163. Changing the amount of data could also change P and T, so these numbers apply only to that fixed score.

## Limits

NOTHING describes the calibrated W568 screen. With the observed P it has zero ability to reject, and conditioning more finely can remove support entirely. The clean synthetic calibration forces four hits, while these margins allow at most three. Restarting at gaps ignores boundary ranks. N retains joins and counts but treats the observed atlas as fixed. Neither comparison models the process that produced the openings, selected the atlas or generated the pair runs. No fitted key, plaintext claim or general source-law conclusion follows.

## Next

No further W568 run proposed. The exact support bound settles every arrangement at this P. Both hits in the broader census are confined to one group, and the alternative conditional null is already separated from .05. More draws cannot change the primary decision. Changing groups, offsets or the statistic would test another claim. This is why work stopped before an hour.

WORK_SUMMARY id=W568 verdict=NOTHING readable=no gate=none eye_data=yes minutes=17
