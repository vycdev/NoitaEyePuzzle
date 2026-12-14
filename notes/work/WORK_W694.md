# W694 — Look for dealt labels at later message forks (Codex worker 5, GPT-6, 2026-12-14 08:24:47–08:59:49 UTC)

## Result

**NOTHING for later-fork enrichment.** Only two of 92 exits used a participant's label. Both used the partner's label after a two-glyph match.
The two hits came from different pairs, short of the required three. The smallest unadjusted tail was .12996 and all eight adjusted values were 1.
Four longer matches gave no hits and involved only two pairs. Even reassigning the nine labels in every possible way could never pass both controls on these exits.
The experiment could detect frequent marking on altered wires, but would usually miss two isolated markers. It supplies no decipherment and leaves rare uses open.

## Test as fixed before running

Fixed before opening the two data files, 2026-12-14 08:25:54 UTC. This is a Tier 1 structural screen of previously exposed data. [W679](WORK_W679.md) reported dealt labels at opening splits post hoc and tested deck entry rules. [W671](WORK_W671.md) verified the deal and used an exact order control. The closest earlier ledger test (notes/IDEAS.md, 1860 R3 “Frame echo”) used a common position or first recurrence. Targeted ledger and data/research-map.json searches for deal, c0, fork/sibling, maximal match, first symbol and post-divergence terms also found return tests, no identical later-fork test. New prediction from [W694](IDEA_QUEUE.md#W694--look-for-dealt-labels-at-later-message-forks) is enrichment of participant labels specifically at different continuations after shared literal strings, including shifted matches.

* Use data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Verify c0 by scripts/work/W679/w679.py (deck tail from seed 234899046). Independently use data/derived/trigrams.csv and verify physical row packing. Use c0 only as a label. Delete c0 through c25 inclusive before matching. Never count an opening.
* In each of 36 unordered panel pairs, scan every diagonal for maximal runs of equal values. Both next glyphs must exist and differ. Keep one record per pair of exit coordinates, longest preceding equal run within the retained text. At each minimum length 2 and 3, score both exit incidences separately. **Either** adds one if this glyph equals the c0 of either panel. **Other** adds one only for the partner's c0. Two exits can score at one fork. Report per pair and count distinct physical (panel,index) positions and scoring positions as diagnostics. Reuse across comparisons is preserved in both nulls.
* With bodies and forks fixed, enumerate all 9! permutations of the nine dealt labels over panel IDs. Also draw 19,999 independent ordered samples of nine distinct values from 0..82 with Python Random(69420261214).sample. Use the same draws across columns. Inclusive upper tails, exact fraction for permutations and (1 + exceedances)/20000 for simulation. Apply Holm step-down at .01 to all eight tails together. SIGNAL requires both nulls to reject on the same statistic at the same minimum length with hits from ≥3 different unordered pairs. Otherwise no positive result. Report discreteness, attainable thresholds and limitations including structural impossibility if sparse. No fitted key, decryption, recovery gate, or fresh-data claim.
* Require agreement on every record with a backward common-suffix enumeration at all unequal exits. Test tiny strings exhaustively (all binary strings through length 6 in pairs including empty, repeats, clipped and terminal runs), strong engineered sibling exits and shuffled IDs. Compare direct scoring with the accelerated tally and verify both null distributions independently. Disagreement blocks interpretation until resolved. Measure sensitivity with positive controls separately from the Eye result. Follow-ups must keep the original decision fixed.

Only the W694 note, scripts, results and ignored generated directory are owned here. Inputs are the two derived files, W679 script, and cited queue, guidance, ledger, map and work notes. I also read the packing convention in scripts/corpus.py.

### Follow-up 1 — attainable decisions on this wire

Fixed 2026-12-14 08:29:19 UTC after the primary screen. Distinguish the nominal permutation resolution from actual power. For each of the four scores, compute exact distributions over all ordered draws from 83 as a cross-check on simulation using an integer assignment DP. Process labels in turn, either skipping each or assigning it to one free panel and adding the score contributed there. Check against direct enumeration on tiny tables, the exact 9! histograms and analytic means. Replay independently by inclusion–exclusion over positive-weight placements with arbitrary completions. Tabulate the smallest score meeting .01 and .01/8, and the smallest tail at the maximum attainable with the dealt set. Hold the wire and the two null reference distributions fixed and treat each of 9! ID permutations in turn as the observed assignment. Count simultaneous passes of Holm and the pair requirement under the original simulation and under the exact 83-label check. This measures feasibility conditional on these labels and exits. No regrading.

### Follow-up 2 — sensitivity to markers placed in the retained wires

Fixed before power simulations. Follow-up 1 conditions on a set with very few opportunities. To let a marker change the wire, take 4,096 independent uniform permutations of all 83 glyph names in the retained panels, holding the nine c0 labels fixed. This preserves the initial matches, gaps and reuse but randomizes accidental hits. Pair all alternatives on each such baseline. No opening material. Count detection by the **original eight-test rule** (same 19,999 tuples, exact order, Holm, ≥3 pairs) after rebuilding all forks. Report detection fractions and pointwise 95% Wilson intervals over independent baselines, conditional on the fixed null draws. No search for better statistics or promotion.

Randomize the original 46 fork records without replacement. Try one intervention per record in that order. Use four mechanisms. (1) One side emits the other label. (2) One side emits its own label. (3) One side emits either, fair independent coin. (4) Both emit the other's label. Randomize side fairly where applicable. Skip a proposal if its touched exit is already marked, it leaves an adjacent repeat in retained text, or the distinct continuations or any preceding match of this or a previously marked fork would be lost. Do not retry the opposite side. A pre-existing correct glyph counts as a mark. At 1,2,3,4,5,6,7,8,10,12,16,20,24 accepted marked forks, rescan, allowing unmarked matches to change. Include the untouched baseline. Separately run (1) and (4) restricted to the four length ≥3 forks at doses 1..4, including the three-pair rule. Report misses of a dose separately and condition estimates on reaching it. Tabulate the fraction with counts as low as the observed two either hits and zero long hits, as a diagnostic only. This experiment measures sensitivity to one kind of intentional marking and to accidental repeat changes, without assuming these are natural texts. Seed the reproducible PRNG by 69420261214 plus replicate index. Verify a sample against the original Python scan and both full randomizations at each dose and check marker persistence and score monotonic lower bounds in every run.

### Follow-up 3 — conditional control for how often each label occurs in each panel

Fixed before constructing this control. The order and tuple nulls vary the ID tags, while actual tags differ in abundance and some continuations may be forced by other shared strings. Keep the nine genuine tags, each panel's retained histogram, every shared cross-panel digram occurrence (location and value), and no adjacent repeats. Freeze all cells belonging to a digram found in two or more panels. Permute the other cells within their panels, uniformly conditional on maintaining these constraints. An accepted swap cannot create a new occurrence of a digram present in another panel. This preserves exactly the cross-panel matches of length ≥2, including aligned ends and right maximality. Count mobile exits and hits, and check whether these conditional supplies change the inference on the same four scores.

Use a reversible random walk, choosing a uniform panel and two uniform mobile indices there independently, including self-loops and forbidden proposals as stays. Starting at the observed arrangement, walk L proposals to a common hub. Start 19,999 independent L-proposal walks there. Under conditional uniformity, the reverse path from the hub has the forward law, so the observed and simulated endpoints are exchangeable given the hub even without convergence. Use L=8192 and L=512 to probe dependence on how far cells move, seeds 6943001 and 6943002 respectively. Inclusive plus-one upper tails, Holm .01 over these eight secondary comparisons. Require three contributing pairs as before. Secondary diagnostics cannot upgrade the primary decision. Report displacement and acceptance. Check symmetry and stationarity by exhaustive small transitions, audit sampled endpoints by full digram reconstruction, and check production transitions against slow legality checks. If trapped, report a weak control.

### Follow-up 4 — do three-way alternatives change the count?

Fixed before grouping exits. W679's motivation concerns alternatives in a group. A pair score can reuse one continuation, and two of three panels might share a longer left context. Search the same retained text for **three distinct panels with three distinct next glyphs** after a common literal substring of length ≥2. For each panel triple and triple of exit coordinates use only its longest shared suffix, counting no terminal without a glyph. Deduplicate across all such triples by physical exit. Either gives one point at that exit if its glyph equals the label of any participant in at least one of its triples. Other requires another participant. No shift of the marker, no extension into the openings. The corresponding pair scores at ≥2 necessarily include every such hit, so this is a specificity and reuse check, incapable of creating more physical hits. Use the same two nulls for these two scores, four secondary tails with Holm .01, require ≥3 distinct supporting panel pairs under the primary definition, no promotion. Enumerate independently by intersecting pairwise suffix records. Validate against naive tiny three-string enumeration and a positive three-group example. Report how many opportunities remain and relate them to the two observed hits.

### Follow-up 5 — relax the frozen glyphs while preserving fork geometry

The second Eye hit is fixed under Follow-up 3. W4 c89 starts (63,79) in E1, W4 and E5, and the same E5 position ends (60,63) in E4 and E5. Four cells must therefore move together if those matches are to survive. Fixed before testing this relaxation. Keep the cross-panel digram **equality relation on coordinates**, panel histograms and no adjacent repeats. Allow shared digrams to change value. Connect corresponding cells of every equal cross-panel digram and take transitive closure. The retained layout gives 78 non-singleton classes, 77 with one occurrence per participating panel and one with multiplicities 1 and 2. First enumerate all legal single-class substitutions for the W4 hit with donors from singleton cells. Also enumerate direct singleton swaps at W1 c101. Check legality by complete reconstruction. These are possibility certificates, no p-values from local move counts.

Use the same exchangeable-hub construction, 19,999 endpoints, 8,192 proposals, seed 6945001. Half of proposals use the singleton swap rule, half try a uniform non-singleton class. For each class choose a target uniformly among labels with sufficient total multiplicity in every involved panel. Draw the class multiplicity of target positions uniformly without replacement in each participating panel. Stay if any are non-singletons, if the target already labels the class, or if the new wire breaks a constraint. If the class changes from u to v, thin acceptance by min(1,D(v)/D(u)), where D(z) is the product over involved panels of choose(total copies of z, class multiplicity). Each specific move and its reverse then have the same weight. Check this by tiny finite transitions. Check fast decisions against direct geometry and audit every endpoint's panel histograms, adjacency and cross-panel digram relation. Report both hit-site mobility rates, displacement, and the four usual tails (secondary Holm .01, no promotion). Lack of mobility limits the diagnostic. No assumption of reaching stationarity from an arbitrary initial wire.

### Follow-up 6 — background opportunities without copied contexts

Fixed before evaluating this baseline. Both hits follow digrams only. Quantify how many such forks, and how many such hits, could be available even without a copied string. Independently uniformly permute the retained symbols in each panel, conditioning on its histogram and no adjacent repeats (uniform shuffle, reject the panel if it repeats). Keep the nine original labels. Generate 19,999 wires with seed 6946001. Report distributions of the number of forks of length exactly 2 and ≥3, physical exits, pair support and the same four primary scores. Use inclusive plus-one upper tails for the four scores, secondary Holm .01, no promotion or new statistic for detecting shared strings. Do not equate the simulated opportunity count with the number of accidental matches in the Eyes.

Independently compute **exact expectations** for the two fork counts and four scores under this panel-shuffle law. Count marked occurrences of short words by contracting one copy to a block and excluding equal adjacencies, including across both boundaries of the block. For each k=2,3 sum over words w of length k. With F_i the expected multiplicity and R_i the expected multiplicity having a successor, use R_i(w) R_j(w) minus the sum of F_i(wz) F_j(wz) over z for distinct continuations. For a required exit z on side i use F_i(wz) times (R_j(w) − F_j(wz)). Check on exhaustively reordered tiny multisets and compare with simulated means in Monte Carlo standard errors. Verify sampled scans independently and report discrepancies.

### Follow-up 7 — exact control under the actual dealing rule

Fixed before the census. Uniform ordered distinct labels need not have the same probabilities as labels from the W679 rounding shuffle. Keep the retained wire and all exit coordinates fixed. Use every nonzero initial state 1..2147483646 once with the W679 Park–Miller 16807 update and nearest-integer index, descending from 82 to 74, tags in natural slot order 74..82. Aggregate the same four score histograms and exact inclusive tails. This is a null over the nine tags alone, with no cipher search, fitted seed, ranked candidates, or body decoding. Four secondary comparisons, Holm .01, no promotion. States are equally weighted even if deals coincide. No prior on the author's chosen seed is inferred.

Use two routes, physical slot swaps as in scripts/work/W671/independent.cpp in starting-state order, and backward paths for individual dealt positions in first-draw-state order. Require all four distributions and nine panel marginals to agree, the final slot marginal to equal exact rounding-bin lengths and sampled deals to agree with W679. Any incomplete range is UNKNOWN. Additional source pointers read for this check are scripts/work/W671/replay.sh and scripts/work/W671/independent.cpp.

## What was run

From the repository root, `bash scripts/work/W694/replay.sh` reproduces the experiments. The driver uses the existing `~/eyeloop/venv/bin/python` (3.12.15, NumPy 2.5.4) because this shell had no `python` and system `python3` lacked NumPy. Apple clang++ 21.0.0, arm64, C++17, -O3. No installs. The native binaries are temporary. The 11 JSON receipts total 197,865 bytes, with a largest file of 66,849 bytes. Seeds are above. [Code](../../scripts/work/W694/) and [compact results](../../results/work/W694/) contain no decrypted candidates. No key fit, recovery gate, or reading test was involved.

| Scripts under scripts/work/W694 | Coverage | Measured seconds |
|---|---|---:|
| forks.py | W679 IDs, plants, 36 diagonally scanned pairs, eight primary tails | 2.09 |
| replay.py | CSV, physical packing, backward scan, direct score checks | 30.37 |
| attain.py | Two exact assignment counts and all alternative ID orders | 13.81 |
| power.py and power.cpp | 248,225 tests plus 182 Python replays | 99.00 + 59.87 |
| conditional.py and conditional.cpp | Two fixed-value controls including audits | 100.04 |
| triples.py | Three-panel intersections, controls and four tails | 1.55 |
| relax.py and relax.cpp | Movable shared values and geometry audit | 92.43 + 19.70 |
| background.py and expect.py | 19,999 rejection samples and exact independent means | 84.64 + 7.91 |
| deal.py and deal.cpp | Two full tag-only censuses, 557.70 and 256.28 seconds | 558.12 wall |

Timings are per successful run, excluding compilation. The exact-mean script initially reached its comparison before the background simulation had written its file. I reran the comparison unchanged after the simulation finished. The two deal counters ran concurrently. The conditional and relaxed walks share conditional.hpp. After extracting this header I rebuilt the fixed-value control and reproduced every result field except elapsed time in 124.71 seconds. At most two CPU-heavy processes ran concurrently.

## Results

### Which continuations matched?

The nine labels were **50, 80, 36, 76, 63, 34, 27, 77, 33** in natural order. The 802 retained glyphs gave 46 forks in 24 of 36 pairs. Of 92 exit incidences, 70 positions appeared once and 11 twice, hence **81 distinct physical exits**. This counts locations, without assuming independence. Only six incidences at five positions contained any of the nine labels. Two were participant hits, both for the partner, both after exactly two shared glyphs.

| Shared sequence | First exit | Second exit | What matched |
|---|---|---|---|
| 62, 9 | W1 c101 → **34** | W3 c34 → 46 | 34 is W3's label |
| 67, 11 | E3 c48 → 21 | W4 c89 → **63** | 63 is E3's label |

All four longer forks are aligned. E1–W1 diverge at c33 and c50 following 4 and 13 equal glyphs. E4–E5 diverge at c32 and c41 following 3 each. None of those **eight distinct continuations** is any dealt label. Only two pairs contribute opportunities at this length, fewer than the required three even if every exit were a hit.

### Fixed tests

| Minimum | Statistic | Hits | Hit pairs | Order mean | Order ≥ / 362,880 | Exact p | Tuple mean | Tuple ≥ / 19,999 | Plus-one p |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | Either | 2 | 2 | 1.33333 | 138,960 | .382937 | 2.20541 | 12,850 | .64255 |
| 2 | Other | 2 | 2 | .66667 | 47,160 | .129960 | 1.10916 | 6,140 | .30705 |
| 3 | Either | 0 | 0 | 0 | 362,880 | 1 | .19266 | 19,999 | 1 |
| 3 | Other | 0 | 0 | 0 | 362,880 | 1 | .09550 | 19,999 | 1 |

All eight Holm-adjusted p-values equal **1**. The first cutoff was .00125. Resolution was 1/362,880 ≈ .000002756 and 1/20,000 = .00005. The tuple column counts exceedances including ties before the plus-one correction. Full coordinates and null histograms are in [primary.json](../../results/work/W694/primary.json).

### Pair counts

Each cell gives **forks / either / other** for one unordered pair. Read only cells above the diagonal. Every pair had twice its fork count in distinct exits within that pair. Cross-pair reuse explains the smaller pooled physical count.

| ≥2 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---|---|---|---|---|---|---|---|
| E1 | 3/0/0 | 2/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 2/0/0 | 1/0/0 |
| W1 | — | 1/0/0 | 2/0/0 | 0/0/0 | **3/1/1** | 0/0/0 | 2/0/0 | 0/0/0 |
| E2 | — | — | 0/0/0 | 0/0/0 | 0/0/0 | 1/0/0 | 0/0/0 | 0/0/0 |
| W2 | — | — | — | 1/0/0 | 2/0/0 | 2/0/0 | 0/0/0 | 1/0/0 |
| E3 | — | — | — | — | 3/0/0 | 1/0/0 | **5/1/1** | 1/0/0 |
| W3 | — | — | — | — | — | 0/0/0 | 2/0/0 | 0/0/0 |
| E4 | — | — | — | — | — | — | 0/0/0 | 4/0/0 |
| W4 | — | — | — | — | — | — | — | 3/0/0 |

At ≥3, E1–W1 and E4–E5 each have **2/0/0**. All other 34 cells have **0/0/0**.

### Independent checks

The [replay](../../results/work/W694/replay.json) verified all 1,036 values from paired physical rows and CSV, and agreed on all 46 records by counting equal suffixes backward from unequal exits. Direct Boolean comparisons matched all 1,451,520 order scores and 79,996 simulated scores. Independent implementations agreed on 19,208 forks across 16,129 exhaustive binary string pairs. All 128 joint permutations of panels and glyph names preserved the counts. The [nine-edge cycle plant](../../results/work/W694/plants.json) gave 18 partner hits over nine pairs and passed all four combinations. Only one of 362,880 ID orders reached 18. Rotating the IDs by four while holding the plant fixed yielded zero.

### Follow-up 1 — actual resolution

The [exact census](../../results/work/W694/attainability.json) covers all 119,276,318,345,184,000 ordered distinct tuples. Each ID placement contributes a fixed weight because the labels are distinct. In an independent calculation, expand the product over panels of `1 + (z^weight − 1)`. Keep only positive-weight placements with no duplicate label. A partial placement on r panels has (83−r) falling (9−r) completions. Summing those polynomials reproduced every histogram bin, including for the nine-label restriction and 168 exhaustive toy matrices.

| Length ≥2 statistic | Exact tuple p at observed | Maximum with these nine labels | Order p at maximum | Simulated / exact tuple p at maximum | Exact tuple threshold at .01 / .00125 |
|---|---:|---:|---:|---:|---:|
| Either | .648470 | 5 | .003968 | .07430 / .075080 | 7 / 9 |
| Other | .305036 | 4 | .000992 | .02145 / .021467 | 5 / 6 |

Even at the best assignment, the tuple test cannot pass an **uncorrected** .01. At ≥3 the nine-label distribution is a point mass at zero for both scores. **0/362,880 orders** passed under either the simulated or exact tuple reference. This is a property of the observed label supply and exit geometry. It does not imply zero sensitivity to an encoder that changes the continuations.

### Follow-up 2 — sensitivity when literal markers change the wire

The [power experiment](../../results/work/W694/power.json) detected 1 of 4,096 untouched baselines. Detection percentages below include the three-pair requirement and both nulls. Each cell has 4,096 replicates. The reciprocal column marks two exits per fork.

| Marked forks | Partner | Own | Fair mixture | Reciprocal |
|---:|---:|---:|---:|---:|
| 2 | 0.63% | 0.29% | 0.34% | 10.16% |
| 3 | 2.44% | 1.42% | 1.29% | 50.49% |
| 4 | 8.35% | 4.93% | 3.30% | 90.14% |
| 6 | 43.99% | 26.37% | 17.14% | 100% |
| 8 | 83.72% | 62.77% | 44.78% | 100% |
| 10 | 98.12% | 88.99% | 73.95% | 100% |
| 12 | 99.88% | 97.68% | 92.24% | 100% |

At two and eight partner marks the respective counts were 26 and 3,429, with pointwise Wilson 95% intervals 0.43–0.93% and 82.55–84.81%. Two or fewer either hits and no long hits occurred in 2,206 baselines and 424 two-partner plants. The construction guarantees at least one visible hit per marked fork. **At most two of the observed 46 forks could carry such a literal mark**, even crediting every hit. No reciprocal mark is present.

Restricting interventions to the four longer forks illustrates the spread constraint. For one-sided partner marks, 3,537 runs reached all four. Of these, 1,371 passed both nulls somewhere before checking pair counts and only 480 passed afterward. Just 2 passed specifically on long partner hits. For reciprocal marks, all 3,380 runs that reached four passed both nulls before checking spread, 2,560 passed afterward, and 5 passed specifically on long partner hits. These overall passes mostly came through the pooled ≥2 score. An additional long pair requires a new match created by intervention. The JSON reports every dose, misses, intervals, score totals and support. Python replayed all 2,912 counts from 182 sampled tests, including the 9! and 19,999 reference tails. These are conditional sensitivity estimates for the stated artificial interventions.

### Follow-ups 3 and 5 — holding label frequencies and match locations fixed

| Preserved in addition to panel counts | Proposals | Mean positions changed of 802 | Either ≥2 p | Other ≥2 p |
|---|---:|---:|---:|---:|
| Actual shared digrams | 512 | 519.66 | .53885 | .36580 |
| Actual shared digrams | 8,192 | 609.04 | .67640 | .44825 |
| Shared digram equality locations only | 8,192 | 769.58 | .56190 | .30655 |

Every ≥3 tail was 1 and every secondary Holm value was 1. The [fixed-value walks](../../results/work/W694/conditional.json) could move 625 cells, including 60 of 81 exit sites and one of the two hits. About 61.5% of proposals moved cells. The [relaxation](../../results/work/W694/relax.json) let every position move at least once. Seven legal local donor choices could change the W4 hit together with E1 c83, E4 c31 and E5 c31, to either 31 or 54. W1 c101 had 34 legal direct swaps. Of 19,999 endpoints, 12,110 changed W4 c89 and 19,317 changed W1 c101.

All 60,000 hub and endpoint arrangements passed their count, adjacency and shared-digram checks. In the relaxed control, all 62 cross-panel digram occurrence pairs survived with no added pairs. Direct rescans at 80 indices per walk agreed. The tiny transition checks gave symmetric kernels, including a one-state example with no movement. Endpoint exchangeability relies on the stated uniform null and reversible transitions. The walk lengths can affect power.

### Follow-up 4 — three distinct alternatives

The [three-way check](../../results/work/W694/triples.json) found exactly three triples, each after a shared digram. Their exits were E1 c85 / W4 c91 / E5 c33, W2 c70 / E3 c104 / W3 c44, and E3 c83 / W4 c57 / E5 c65. None of nine exits hit. The sole dealt value was 27 at E5 c33, belonging to E4 outside that triple. All four tails were 1. The two enumeration routes agreed. The control covered 19,710 tiny inputs and the three planted triples produced all nine partner hits.

### Follow-up 6 — background matches

Independent panel shuffles gave **42.97** two-glyph forks on average (central 95% range 31–56), versus **42** observed. The corresponding figures for longer forks were **0.546** (0–2) versus **4**. This background can readily supply short opportunities. These comparisons do not classify any individual match as copied. The fixed-label tails for ≥2 either and other were .47095 and .22620. Both longer tails and all four adjusted values were 1.

For the [exact calculation](../../results/work/W694/expect.json), split n identical copies into b blocks with inclusion–exclusion weight (−1)^(n−b) choose(n−1,b−1)/b!. Multiply across symbols and count orders of the blocks. For a distinguished word, add one special block and exclude equal adjacencies to its first and last symbols. Also count its terminal placements separately. This gave 42.95856 and 0.54574 expected forks, and expected either/other counts 1.59218/0.90453 at ≥2 and 0.01942/0.01117 at ≥3. All six [simulated means](../../results/work/W694/background.json) were within 1.86 Monte Carlo standard errors. Direct checks covered 636 word counts, 23,376 tiny panel pairs and 100 sampled full-wire rescans.

### Follow-up 7 — generator-specific control

The [two censuses](../../results/work/W694/deal.json) agreed bin for bin over all 2,147,483,646 starting states. The first implementation used nine actual swaps per state. Later swaps cannot change those slots. The second advanced each draw by its own modular stride in first-draw-state order, which visits every starting state once since 16807 is coprime to the modulus. It traced the origin of each selected card through earlier swaps. All nine label marginals agreed, the slot 82 counts matched exact rounding intervals, and 34 sample deals agreed with W679.

At ≥2, **1,396,208,043** states reached two either hits (p = .650160), and **660,971,173** reached two partner hits (p = .307789). At ≥3 both tails were 1. All four adjusted values were 1. The slight change from uniform distinct labels does not affect the conclusion.

## Limits

The evidence concerns literal next glyphs after shared strings, outside c0–25. The two observed hits could be coincidences. Counts alone cannot identify a true textual branch, and shared ciphertext does not imply a shared cipher state or plaintext. The label controls assume exchangeability under their respective laws. The panel controls assume conditional uniformity, which a stateful cipher need not obey. The secondary comparisons address specific sensitivities and cannot substitute for the eight fixed comparisons.

The result is negative for enrichment under the stated rule. The observed supply of labels made rejection impossible conditional on those exits. An intervention can change that supply, as the plants demonstrate. The long-only and rare-marker hypotheses remain underpowered. No finding here tests the uniqueness of the original deal, recovers a key or plaintext, or excludes a cipher family.

## Next

No further test on these same literal exits is warranted. The exhaustive order bound prevents a pass, and the longer runs supply only two pairs. More null draws cannot change either limitation. New offsets, substituted labels or portions of the opening would change the prediction. I stopped before an hour once the specified counts, attainable decisions, intervention sensitivity, and controls for panel usage, match structure and the actual dealing rule were covered.

WORK_SUMMARY id=W694 verdict=NOTHING readable=no gate=none eye_data=yes minutes=35
