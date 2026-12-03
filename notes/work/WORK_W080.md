# W080 — Compare reset-marker clocks on registered copies (Codex worker, GPT-6.2 Sol, 2026-12-03T11:23:46Z–2026-12-03T12:00:38Z UTC)

## Result

None of the 83 Eye glyphs gave equal last-marker ages at the starts of copied passages in four body pairs.
Four glyphs produced any exact matches, each confined to one body pair even before disagreements were counted.
Allowing arbitrarily many ordinary uses of the marker still gives at most one body pair. No shared literal marker of two or more glyphs can give even one equal-age comparison.
A synthetic marker passed in all eight body pairs while preserving all registered equality patterns.
This closes the tested copy-start signatures. The text and reset rules outside these signatures remain unresolved.

## Test as fixed before running

Protocol recorded at 2026-12-03T11:25:26Z before reading the Eye tables or running controls.

- W080 tests I2257-1 as narrowed by its checker. Targeted ledger and map searches found no earlier last-marker age test at these endpoints. The atlas tests compatibility of independently reset flank maps, RELABELSHIFT tests differences between disjoint core offsets, and W047 tests physical marker deletion at right edges. The earlier SPACECLASS and SPACETRIM results concern roles preserved by aligned glyphs. Here a marker supplies a clock even when it lies outside the map. [Checker](../check/CHECK_2257.md#ideas) · [Atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md#passage-table) · [W047](WORK_W047.md) · [Earlier facts 170–171](../EYE_FACTS.md).
- Read the P01–P18 table and the orthodox values in `data/derived/trigrams.csv`, using the existing read-only loader. Check against `data/derived/messages.json`, whose position-by-position values also supply the independent replay. Drop raw index 0 as specified by the atlas. See the input correction below. Validate the given core coordinates and equality patterns. Keep the table's zero-based body coordinates. Use all 83 body labels. Preserve natural body order E1,W1,E2,W2,E3,W3,E4,W4,E5 and orient each pair in that order. The signed offset is the later body's start coordinate minus the earlier body's.
- For each distinct ordered pair of endpoint cells, find the last occurrence of the proposed label in each interval `[24, start)`. A missing marker on either side makes the comparison ineligible for that label. A positive equal-age comparison contributes a hit. For each label, count distinct (unordered body pair, signed offset) among hits, and count distinct unordered body pairs among hits. Any unequal age in a both-marked comparison vetoes the label, including an unequal row sharing a pair and offset with a hit. Deduplicate identical endpoint comparisons first and reuse each endpoint's age across rows. Also report raw hits, contradictions and reused reset positions.
- A candidate qualifies with hits in at least four distinct unordered body pairs and zero vetoes. A packet's statistic is the largest count of hit pair-offset groups over qualifying labels, or zero with no qualifier. Use 399 independent packets from Python `random.Random(800801)`. In each packet rotate each body suffix `[24, end)` uniformly over legal cut points, including identity. Reject rotations with an adjacent repeat at either join (the retained prefix to the rotated suffix and the old suffix end to its beginning when these become adjacent). Keep body lengths, the prefix, number of each glyph per body and all atlas coordinates fixed. Reapply the full 83-label menu. The inclusive upper tail is `(1 + count(null statistic >= Eye statistic)) / 400`. Log legal rotation counts and the distribution of maxima.
- Before Eye scoring, replay a hand-built marker plant spanning four distinct body pairs and three distinct signed offsets. Include a repeated pair-offset and duplicate endpoint, a shift of one latest marker by one cell, a missing predecessor, a marker at body cell 24, a current-cell marker, and cuts that create each type of double join. For the primary Eye run, compare the forward age snapshot to a separate position-list/binary-search replay, using the retained JSON for the real packet. Replay every label and every sampled null maximum, with separate construction of legal rotation cuts. Report any input or control failure before grading.
- An independently replayed qualifier and inclusive tail at most .05 is a conditional SIGNAL. Zero qualifiers is NOTHING for this copy-start signature. A qualifier above .05 is UNCLEAR. A failed check blocks grading. This structural test generates no plaintext, key fit or gate output.

Input correction recorded at 2026-12-03T11:27:01Z. The first command stopped at a frame-value assertion before it scored any marker. Both published tables place glyph 66 at raw index 1, the first body cell. The nine variable frames occupy raw index 0 and are dropped. The frozen atlas coordinates, body crop and age rule still use `values[1:]`.

## Follow-up A fixed before running — preserve the registered cores in the null

Recorded at 2026-12-03T11:28:44Z after the primary run.

Freeze body cells before 24 and every cell in the union of registered cores. In each maximal intervening or terminal gap, uniformly shuffle its own glyph multiset, independently by gap. Reject permutations with a double internally or at a frozen neighbour. Use 399 independent packets with Python `random.Random(800802)`, with a cap of 1,000 draws per gap per packet. Exhaust the tiny gap multiset {0,0,1,2} with boundary cells 0 and 1 to verify the rejection predicate independently. Check the invariants and repeat the independent replay for all packets. Reuse the primary scoring and inclusive tail. This is a sensitivity analysis of the primary test. A lead that failed this control would have weaker support. Zero qualifying Eye markers still closes only the original signature.

## Follow-up B fixed before running — a clock that wraps

Use the same marker ages and the 6,806 settings formed by the 83 labels and periods 2–83. An age comparison hits if the two positive ages agree modulo the period. Require at least four body pairs, zero both-marked comparisons with unequal residues, and at least one unequal unwrapped age. Rank qualifying settings by (body pairs, pair-offset groups, period), lexicographically descending. Grade the maximum over the full menu in each original packet and each of the two null families. Use the larger of the two inclusive upper tails, with .025 as the threshold shared via Bonferroni with Follow-up C. A replayed qualifier passing that threshold is a conditional lead. A replayed qualifier above the threshold is UNCLEAR. Zero qualifiers closes this menu. A positive control puts one predecessor five cells earlier in the hand-built packet, and a negative shifts it a further cell. Compare gcd/divisor enumeration with direct residue checks over all periods. Exact-clock hits alone do not count as evidence for wrapping.

## Follow-up C fixed before running — one ordinary use of the marker per body

Use the same comparison set and 83 labels. For each label, a body may ignore zero or one occurrence of that label as an ordinary glyph. A single choice applies to every endpoint in that body. Keep the original eligibility set fixed. A skipped latest occurrence must leave an earlier same-label occurrence for every originally both-marked comparison it affects. Require consistency at all eligible rows and at least four distinct body pairs. A marker must need at least one skip to enter this variant. Search all relevant choices and use the smallest total number of skips, with a reproducible tie order. Rank qualifying labels by (body pairs, pair-offset groups, negative minimum skips) descending. Apply the full procedure to each of the two null families, use the larger inclusive tail and grade at .025 as in B. Add one distractor occurrence at one planted endpoint and require recovery by one skip. Move the true predecessor where no allowed skip can fix it as a negative. Independently enumerate bodies' choices and replay any winning skip witnesses by rescanning the original slices. A replayed qualifier above threshold is UNCLEAR. Zero qualifiers closes this one-skip model with fixed eligibility. These are structural checks on observed marker ages.

Control clarification recorded at 2026-12-03T11:30:31Z before running the follow-ups. For B, shifting the same predecessor from five to six cells earlier must remove period 5 but may admit divisors of 6. A second negative keeps the five-cell shift and moves a different predecessor one cell, forcing a gcd of one and rejecting every period.

## Follow-up D fixed before running — exact support of the core-fixed null

Recorded at 2026-12-03T11:34:27Z after the two sampled nulls.

A registered start is outside the open shuffle gaps. If a candidate glyph is present in a gap to its left and no later fixed cell or marker-bearing gap contains it, that start's age depends only on the gap's latest marker cell. The gaps' histograms fix which comparisons are eligible. For each of the 83 labels, require four eligible pairs, then translate every equal-age requirement into a difference between two latest marker positions. Collapse these equations into connected components with integer offsets. Compute the exact probability under the Follow-up A null for each label by summing each component's allowed root positions, multiplying the independent gap probabilities at those positions, then multiplying across components.

Count each gap's latest-marker distribution exactly over all distinct multiset permutations with legal joins and no doubles. Group ordinary glyphs by remaining count while tracking the marker, the right boundary glyph and the last placed glyph separately. First test against brute force on short gaps, including boundary glyphs equal to the marker. Verify each component probability by independently assigning an absolute root position and propagating each equation. Cross-check observed eligibility and reset locations against a direct scan. Cap each distinct gap count at one million visited states. A cap leaves its probability UNKNOWN. Report exact zero if every label is impossible, or bounds on the chance that any label qualifies using the largest individual probability and their sum capped at one. This characterizes one artificial null and leaves the original Eye decision rule in place.

Control detail recorded at 2026-12-03T11:35:42Z before the exact run. Use 180 tiny multisets of length 2–7 from seed 800814 and a hand-built consistent and inconsistent difference graph.

## Follow-up E fixed before running — allow movement between gaps

Recorded at 2026-12-03T11:37:30Z after the exact fixed-gap support check.

Retain every frozen cell from Follow-up A, but pool all mutable suffix cells within each individual body. Uniformly shuffle each body's pooled multiset and reject any resulting double in the body. Generate 3,999 independent packets with Python `random.Random(800815)`, at most 1,000 draws per body per packet. Check each sample's frozen cells, body counts and no-double constraint. Apply the full primary menu and independent replay, recording qualified maxima as well as the largest unvetoed body-pair count. Keep the primary decision unchanged. If this null also never qualifies, report its one-sided exact 95% upper bound under independent sampling and use the separate geometry test to distinguish zero observed frequency from a structural obstruction.

## Follow-up F fixed before running — geometric power for one reset per body

Use the atlas geometry and body lengths, without using observed glyph identities. Place an anonymous marker zero or one time in each body at or after 24 and apply the primary eligibility and conflict rules. First test all suffix positions. Then restrict the marker to cells outside every registered core, as a counterfactual reserved marker. Exhaust every choice of four registered rows in distinct body pairs. Each imposes a marker-position difference. Enumerate the legal roots of each difference-equation component and replay every proposed marker placement against all 18 rows. Bodies unused by the four selected rows can be left unmarked because removing their markers cannot introduce disagreements among the chosen rows. This proves existence or absence within these domains and this one-marker-per-body class. Deduplicate minimal-support placements and independently check relaxed interval and cycle contradictions. A second check replays all winning arrangements using an actual synthetic no-double sequence with the full 83-glyph menu. This is a geometry and power check. It makes no claim that any planted marker or copy assignment is real.

Replay detail recorded at 2026-12-03T11:39:03Z before the geometry run. Use a cyclic 82-filler carrier with per-body synthetic offsets chosen to give no filler hits at any registered offset. Each filler occurs at most once in each relevant suffix prefix. Replacing one filler per body with marker 82 can only remove filler comparisons. Thus the independently rescanned marker plus the filler proof covers the full menu for every witness. Explicitly rescore the full menu on one witness per observed support count in each domain as a cross-check.

## Follow-up G fixed before running — copy-local reset glyph names

Recorded at 2026-12-03T11:40:16Z after the one-marker geometry and pooled null runs.

Allow one fixed marker label per assigned body. A registered row can attest a correspondence only when its published core map carries that label to the other body's label and their last-marker ages agree. For every registered row between assigned bodies, disallow unequal ages when both markers are present and disallow misaligned marker identity whenever either label occurs in the core. Search all 83 labels on both sides by reading the registered partial maps and joining their consistent options. Require mapped agreeing rows in at least four distinct connected body pairs and two distinct connected components of supporting physical reset cells. This keeps transitive comparisons of the same four or fewer predecessor cells from supplying both reset events on their own. Rank by (supporting body pairs, supporting pair-offset groups, reset-cell components), descending. Reapply the full search to 399 independently pooled core-fixed nulls with seed 800816, using the same inclusive upper tail. A replayed qualifier at .01 or less is a conditional lead from this exploratory variant. A qualifier above .01 is UNCLEAR. Zero qualifiers leaves this locally renamed, map-attested model unconfirmed.

Use a no-double four-body plant with different reset labels and mapped support in four body pairs from two independent reset events. A control moves one predecessor by one cell, and another moves one marker inside a core while preserving its equality pattern. Independently rebuild the row correspondences from aligned source positions, rescan predecessor slices and compare the entire qualifying assignment set by enumerating the products of relevant body-label domains. Cap the independent product at 100,000 assignments per body subset per packet. An unfinished replay leaves the corresponding grade UNKNOWN. This checks transported marker roles and clocks without constructing a decoder.

Implementation correction recorded at 2026-12-03T11:41:40Z. The first G run stopped during null replay because a zero-valued score tuple was truthy in Python and was incorrectly kept as a qualifier. Both paths now compare explicitly with the zero sentinel. The menu and scoring rule were unchanged.

## Follow-up H fixed before running — allow repeated resets and audit pooled-null support

Recorded at 2026-12-03T11:43:40Z after the copy-local marker run.

Between consecutive registered starts in one body, only the last new marker can affect any tested age. Enumerate these possible latest positions, including no new marker, for the two disjoint components of the body-pair graph. First allow any number of occurrences of one reserved marker outside all registered cores. Keep only vectors whose effective marker positions have no adjacent repeat. Compare all eligible ages, including all vetoes, and report the exact maximum number of supporting body pairs over both components. A witness uses the effective positions only, so dropping hidden earlier occurrences from an interval preserves the ages and the no-double rule.

Then use the actual glyph counts and frozen cells of the pooled null. For each of the 83 labels and body, enumerate all latest-position vectors under the exact movable marker count. Weight each vector by the number of placements it represents. A chosen latest among the movable slots of one interval has binomial weights from earlier usable slots. Keep any frozen predecessor, and account for movable placements after the final start. Omit the no-double restriction in this count, so exact impossibility in this larger space certifies impossibility for the pooled null. If the larger space admits qualifiers, report its per-label probabilities and witnesses as a relaxation only. This does not revise the sampled null or the original grade.

Validate the weighted per-body vector against all placements on 160 tiny fixed/movable layouts from seed 800817. Check the observed vector for every real body and label. Replay component scores using a separate broadcast comparison of last-marker ages over every enumerated vector product. Cap this replay at two million products per component and label. A cap leaves its exact conclusion UNKNOWN.

Runtime correction recorded at 2026-12-03T11:45:09Z. Python 3.9.6 on PATH could not import NumPy. The independent replay uses an exhaustive standard-library Cartesian product with the same per-component cap. No packages were installed.

## Follow-up I fixed before running — count the pooled null with no doubles

Recorded at 2026-12-03T11:46:44Z after the relaxed support enumeration.

Only glyph 64 can qualify in the pooled null's larger space that allows doubles. Count this one remaining label exactly under the actual rejection rule. Enumerate every no-veto marker-age vector assignment with at least four body pairs, using the earlier relaxed support and replay cap. For each required body vector, translate its latest marker positions into forced and forbidden mutable slots. Count legal pooled multiset permutations with those slot constraints and divide by the count with neither constraint. Process all mutable gaps together, tracking glyphs that border a gap and the marker explicitly, and grouping the other labels by remaining count. Multiply independent body probabilities, sum the disjoint age vectors and report the resulting exact fraction for any qualifying label. Cap each distinct constrained body count at 1,000,000 states and report UNKNOWN on a cap.

Check the counting kernel against direct permutation enumeration on 128 tiny frozen/mutable bodies from seed 800818. If the true null can qualify, construct one independent no-double winner with rejection sampling from seed 800819, with a 10,000-attempt cap per body, and replay both the original and checked age implementations. A witness failure leaves the independent confirmation of positive support UNKNOWN. This explains the null's behavior without moving the original tail or threshold.

## Follow-up I continuation fixed before running — release completed boundary labels

Recorded at 2026-12-03T11:49:35Z. The initial counter hit its one-million-state cap. Keep that receipt. The continuation counts exactly the same permutations with the same cap, processes the disjoint gaps in ascending length and stops distinguishing a glyph after its last boundary or slot-constraint use. When a released glyph was printed immediately before the next cell, carry its remaining count as the ordinary predecessor. Retry the independent witness for each relaxed winning layout whether or not exact counting completes. No threshold or probability definition changes.

## Follow-up J fixed before running — preserve the registered equality patterns in a planted reset

Recorded at 2026-12-03T11:49:35Z after the reserved-marker ceiling.

For a dedicated marker present in copied material, its occupancy must agree at the aligned core positions and at equal-label cells within a core. Build components of these coordinate equalities using the published core patterns. Independently reconstruct the components by graph traversal. Reject a component if it forces adjacent markers or merges two distinct glyph classes within one side of a core. In each disconnected body-pair component, exhaust the choice of zero or one remaining copy-linked marker component and any non-adjacent resets outside all cores. The exact endpoint-state enumeration from H supplies the maximum number of matching body pairs with no contradictions. Keep the two-million-vector replay cap per choice and a total cap of 30 million vector products. A cap leaves its upper bound UNKNOWN.

Use the best replayed witness to build a synthetic nine-body carrier. Use one marker symbol at the chosen cells. Color remaining within-core equality classes so unequal classes stay distinct and adjacent glyphs do too. Fill all 83 labels and verify every synthetic core equality pattern, marker alignment, absence of adjacent doubles and the result of the full 83-label scan independently. This is a feasibility control using the observed window shapes. No original glyph is nominated by the synthetic solution.

Counting correction recorded at 2026-12-03T11:50:29Z. A tiny exhaustive control caught a missing multiplicity for choosing among ordinary labels with the same remaining count. The continuation stopped before counting the real-derived null and now includes that multiplicity.

## Follow-up K fixed before running — independently check the rare null rate

Recorded at 2026-12-03T11:52:47Z after the exact pooled count and its synthetic witness.

Validate the exact pooled-null probability by independently estimating the no-double acceptance rate for each required body and each required relaxed winning age vector using 20,000 draws per setting from seed 800820. Sample marker positions uniformly under the required forced and forbidden cells, then shuffle the remaining multiset independently and check doubles directly. Compute each unconditioned marker vector weight from a single binomial ratio and cross-check the earlier enumeration. Combine the simulated acceptance rates with those weights. Propagate a simultaneous 99% Hoeffding interval for the acceptance rates through the exact ratio. The validation passes if the exact count lies inside the resulting interval. This checks an artificial null with targeted sampling and does not rescore the Eye data.

## Follow-up L fixed before running — allow a reset word or arbitrarily many ordinary uses

Recorded at 2026-12-03T11:57:33Z after the shape-matched control. Targeted ledger searches found tests of synchronizing reset words in supplied mechanisms. They did not find a previous comparison of aligned literal predecessor words at these starts.

For a fixed ordered, unequal two-glyph marker, define its age from its final cell. Both cells must be at or after 24 and the marker must end strictly before the registered start. Apply the original four-pair, zero-veto rule to all 6,806 possible markers. Also compute a strict upper bound that allows any earlier occurrence, even if it is followed by another occurrence of the same word. Any shared literal marker of length at least two must end in a fixed ordered pair, so an upper bound below four body pairs closes that entire multiple-glyph literal-word signature. Replay the upper bound by independent per-body occurrence lists.

For a single glyph, instead allow an arbitrary choice of which printed occurrences are resets. Use the same exact endpoint-vector method as H, with each candidate's printed positions as the only possible reset sites. Keep coherence across all starts in each body and veto unequal ages whenever both chosen markers are visible. Grade the largest number of body pairs over all labels, with a threshold of four. Keep this more permissive result separate from the original visible-marker rule.

Compare each variant to all 399 original rotations and 399 pooled core-fixed nulls with fresh seed 800821. Reapply the full menu, take the larger of the two inclusive upper tails, and use .025 for each of the two exploratory variants. Only a replayed four-pair result that passes its adjusted threshold qualifies as a lead. Freeze a four-pair hand plant with a common two-glyph reset word and a one-cell corruption. For arbitrary ordinary uses, place two distractors after the true marker in one body, then move the true marker by one cell as a negative. Verify every exact maximum by independent age sums or direct endpoint-vector combinations.

## What was run

Python 3.9.6 with the standard library. Run from the repository root with `python3 -B`. The independent E/F commands and the final reproduction used at most two heavy processes. The table gives measured execution times for the completed runs and links their compact receipts. All timings and seeds are in the receipts or protocols.

| Script and arguments under `scripts/work/W080/` | Completed work | Seconds |
| --- | --- | ---: |
| `reset_clocks.py --controls-only` and `reset_clocks.py` | Hand plant, 83 Eye labels, 399 rotation packets and independent replay | 1.42 for the full run |
| `reset_followups.py` | 399 rotations, 399 fixed-gap shuffles, 6,806 wrap settings and 83 omission candidates per packet | 9.57 |
| `exact_gap_null.py` | Fixed-gap support proof and 180 exact tiny-gap controls | 0.17 |
| `pooled_geometry.py pooled` | 3,999 pooled core-fixed packets and full replay | 20.91 |
| `pooled_geometry.py geometry` | 1,257 four-row subsets in each one-marker domain | 8.38 |
| `transported_clocks.py` | Core-map join, 399 pooled packets and independent product replay | 5.49 |
| `endpoint_support.py` | 254,860 reserved-marker products and 164,093 relaxed pooled products | 1.43 |
| `pooled_exact.py` | Exact no-double count for the sole remaining pooled candidate, plus an independent witness | 3.64 after the retained cap |
| `core_shape_plant.py` | 92 coordinate-component choices and 14,947,582 independent vector products | 34.11 |
| `pooled_probability_replay.py` | 320,000 conditional acceptance draws across 16 settings | 17.91 |
| `literal_marker_variants.py` | 6,806 possible word suffixes, 83 arbitrary-use labels and 399 packets in each of two nulls | 21.33 |

[Scripts](../../scripts/work/W080/) · [Receipts](../../results/work/W080/).

## Results

The two derived sources agree on all nine bodies and 1,027 body glyphs. The 18 registered rows give 18 distinct endpoint comparisons, 28 distinct endpoint cells, eight unordered body pairs and 12 pair-offset groups. The 83-label menu supplied 1,494 label-by-row comparisons. Both predecessors were present in 214. Eight agreed and 206 disagreed. No glyph hit more than one body pair, even allowing every disagreement.

| Glyph | Rows with equal ages | Ages at those starts | Both-marked disagreements | Distinct hit pairs / pair-offset groups |
| ---: | --- | --- | ---: | --- |
| 8 | P08 | 14 | 3 | 1 / 1 |
| 17 | P09, P10 | 34, 48 | 0 | 1 / 1 |
| 26 | P09, P10 | 1, 15 | 8 | 1 / 1 |
| 27 | P15, P16, P17 | 33, 39, 40 | 0 | 1 / 1 |

The repeated rows for glyphs 17, 26 and 27 each reuse their two preceding physical glyph cells. For glyph 27 those cells are W4:34 and E5:32. The Eye maximum and all 399 rotation maxima were zero, giving inclusive **p = 1.000**. Legal cut counts in natural body order were 74, 77, 93, 76, 110, 95, 94, 93 and 88. The hand plant gave five agreeing comparisons in four pairs and four pair-offset groups, across three numeric offsets. After shifting one predecessor, all four pairs still had hits and one additional row vetoed the marker. Removing the last body's marker reduced support to three pairs. The separate binary-search implementation agreed on all label summaries for the Eye packet and every rotation. The selected outputs read were the eight matched rows and their predecessor coordinates. No text was generated. [Primary receipt](../../results/work/W080/primary.json).

| Follow-up | Outcome |
| --- | --- |
| A and D, fixed-gap null | All 399 packets had a best unvetoed support of one pair. Exact support is zero for a four-pair qualifier. Eight labels can have four eligible pairs. One has an inconsistent offset cycle and seven have empty shared root intervals even allowing doubles. Independent difference-constraint replay agreed. |
| B, wrapping clock | Zero Eye qualifiers. A wrapping clock qualified in 224/399 rotation packets and 84/399 fixed-gap packets. A planted five-cell shift recovered period 5. One six-cell shift admitted periods 2, 3 and 6. Mixed five- and one-cell shifts eliminated every period. |
| C, one ordinary occurrence per body | Zero Eye qualifiers and zero qualifiers in both sampled null families. A local upper bound already limits all eight Eye labels with enough eligible pairs to at most one pair with a feasible individual hit. The distractor plant recovered a single skip. The independent enumeration checked 44 Eye plans and 28,544 null plans. |
| E, pooled null | Zero qualifiers in 3,999 packets. The best unvetoed pair count was one in 3,987, two in three and three in nine. The sampling-only one-sided 95% upper limit on the qualifier rate was .00074884. |
| F, one marker per body | The unrestricted geometry yielded 24,797 distinct qualifying placements from the four-row subsets, including 874 with eight body pairs. Restricting every marker to outside all cores yielded 54 candidate placements for the selected four rows. All failed elsewhere in the registry. |
| G, mapped local labels | Three Eye pairs admitted at least one local mapped option, with 11 options in all. They form the E4/W4/E5 triangle, which falls short of four connected pairs. The two-event plant passed and both corruption controls failed. The independent replay tested 3,130 candidate products over the nulls. None qualified. |
| H, repeated reserved resets | Even allowing arbitrarily many resets outside all cores, the exact maximum is **two pairs**, one in each body-graph component. The matching synthetic witness puts markers at E1:49, E2:61, E4:24 and W4:27. In the pooled space that allows doubles, only glyph 64 could qualify. |
| I and K, exact pooled rarity | Four disjoint winning age layouts for glyph 64 remain feasible under the no-double rule. The exact chance of any qualifier is **0.00000357402** per pooled packet, with a **98.58%** chance of zero in 3,999. An independently generated legal packet passed in four body pairs. Conditional simulation estimated 0.00000354383 with a simultaneous 99% interval of [0.00000254423, 0.00000493652], covering the exact count. |
| J, core-shape plant | All 90 marker coordinate components were checked. Across 92 choices including the two no-component options, the maxima were two early and six later pairs. The resulting 83-glyph, no-double carrier preserves all 18 registered equality patterns and marker alignments. Its planted glyph alone qualifies. It supports all eight body pairs and eight pair-offset groups with zero disagreements. |
| L, literal marker words and arbitrary ordinary uses | None of 594 aligned bigram lookback cells agree. No shared bigram ends at equal positive ages in any of the 18 rows. A fixed literal marker of any length at least two would imply one of these shared suffixes. Across all earlier single-glyph occurrences, even an unconstrained choice of which occurrence to use on each side supports at most one body pair per glyph. Neither exact variant qualified in either of the 399-packet nulls. The positive controls each reached four pairs and the corruptions removed that support. |

The initial pooled exact count hit a one-million-state cap. The same count completed after releasing completed boundary labels. Its small exhaustive checks required one multiplicity correction before the completed run. The transported test also required an explicit zero-score check before its completed replay. The three input hashes in the primary receipt were verified. All 11 completed runs reproduced their receipts under a different Python hash seed apart from the elapsed-time fields. The 12 compact receipts including the initial cap occupy under 0.5 MiB. [A–C](../../results/work/W080/followups_abc.json) · [D](../../results/work/W080/exact_gap_null.json) · [E](../../results/work/W080/pooled_null.json) · [F](../../results/work/W080/one_marker_geometry.json) · [G](../../results/work/W080/transported.json) · [H](../../results/work/W080/endpoint_support.json) · [I cap](../../results/work/W080/pooled_exact_initial.json) · [I](../../results/work/W080/pooled_exact.json) · [J](../../results/work/W080/core_shape_plant.json) · [K](../../results/work/W080/pooled_probability_replay.json) · [L](../../results/work/W080/literal_marker_variants.json).

## Limits

The atlas row coordinates were chosen through earlier Eye work and some windows overlap. These are eight body pairs, and multiple rows can encode the same reset relation. Rotation controls retain fixed coordinates and body counts while changing the registered cores. The fixed-core nulls preserve the registered material but use artificial distributions for the gaps. The exact pooled-null probability describes that randomization only.

The negative result applies to a strictly preceding printed reset at or after body cell 24, equal ages measured in body cells, the 18 atlas starts and the frozen variants. The outside-core ceiling is a statement about available positions at these starts. It explains why a marker absent from all cores could never reach the four-pair threshold. The successful plant establishes feasibility for a marker inside the cores. It supplies no recovered text or recovery-gate credit. Earlier resets, hidden indicators, other phase rules, and the true copy boundaries remain unknown. The unrestricted literal-marker bound leaves no remaining occurrence or word length to try at these starts under an equal body-cell clock. A different clock law or independently registered copies would supply a new prediction.

## Next

Register long candidate copies with independent endpoint cells, then apply the same clock rule without changing the marker menu or threshold. Estimate 60–90 minutes once a defensible independent catalogue exists.

WORK_SUMMARY id=W080 verdict=NOTHING readable=no gate=none eye_data=yes minutes=36
