# W290 — Check cycle consistency of periodic offsets across atlas passages (Codex worker, GPT-6.2 Sol, 2026-12-04 20:12:58–20:35:03 UTC)

## Result

Both periods contradicted the signed-offset equations on P01–P09. Neither yielded a checked held-out prediction.
All 24 supplied-mask plants passed, and neither set of 24 controls produced a lead. A one-site change confined to holdout defeated all 24 fresh plants.
Every deletion of up to two rows left the fixed Eye constraints inconsistent. Every period-17 row failed on its own. At period 34 the largest consistent set retained three overlapping rows from one alignment.
The finding is conditional on what the registered passages copy. The test produced no Eye plaintext or mask.

## Test as fixed before running

Fixed at 2026-12-04T20:14:46Z before opening either derived Eye file or generating any experimental packet. Inputs are the two named derived Eye files, P01–P18 in the [passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md), and the published data conventions. Use the natural order E1,W1,E2,W2,E3,W3,E4,W4,E5 and the canonical triangle reading. Skip physical trigram zero in each panel. Body index zero is the first remaining trigram in each panel, on one shared absolute body clock. Never rebase at a passage or close masked gaps. Rank the sorted inventory of body glyphs over all panels as 0–82. Fix this chart, the two periods 17 and 34, and every atlas placement. Reading `scripts/corpus.py` supplies the triangulation convention. Its command-line entry point rewrites derived files, so use read-only validation.

The targeted idea and map searches located I2228-6, I2257-12 and the shared-reset periodic substitution capacity test. W129 examined phase coincidences with openings and atlas cells masked and nominated 17. W186 verified registered additive rank differences at periods 17 and 34 with known synthetic source copies and a supplied chart. W267 used this atlas split for glyph-conditioned arrows on the center-first subset at periods 3, 5 and 7. None of those tests imposes shared additive phase differences on all registered pairs at periods 17 and 34. [W129](WORK_W129.md) · [W186](WORK_W186.md) · [W267](WORK_W267.md)

- For each registered coordinate pair `a → b`, impose `K[phase(b)] − K[phase(a)] = rank(b) − rank(a) (mod 83)`. This requires the pair to align equal source ranks under one shared additive mask. Use P01–P09 for training. Deduplicate unordered physical pairs within an enrolled set, orient along natural panel order, and keep every supporting row ID. Keep all distinct coordinate pairs even when they have the same phase pair or rank difference. In first-atlas order, add an edge to a spanning forest if it joins separate components. Every other edge closes a signed fundamental cycle. A nonzero sum certifies inconsistency for the enrolled premise. Record forest edges, residual counts, and the first signed witness with physical coordinates, glyphs and row provenance for each period. A loop or parallel pair counts as a cycle. Independently check the same equations via modular row elimination and a new physical triangle reconstruction.
- For P10–P18, exclude any pair with an endpoint appearing in any training pair before deduplicating the remaining pairs. Seal the training equations and decision before scoring held differences. Forecast only for a consistent training system, using a training path connecting the two observed phases. Both phases must occur in training, including for a zero-length same-phase forecast. Tabulate connectivity exposure separately for inconsistent training. The power floor is 12 distinct predictions pooled over at least two unordered panel pairs. Report the counts at each panel pair and whether 12 could be attained in each of two groups. A positive requires the floor, zero training contradictions and agreement at every forecastable held pair. Pairs without a prediction remain unscored. Sparse coverage without a contradiction is unpowered. Any contradiction excludes only the corresponding conditional equation set.
- For the whole two-period selector, eligible candidates score by predicted count, then number of represented panel pairs, with shorter period breaking nomination ties. Place every packet without an eligible candidate below all candidates. For the tail use the two score components only and count ties inclusively. For each packet draw 199 independent vectors of per-body phase origins uniform on 0–33, using the same vector modulo each candidate period. Preserve every label, edge and train/hold physical mask. Rerun both periods, the forecast checks and the selector. The fixed tail is `(1 + count(null score ≥ observed score)) / 200`. A lead requires a passing selector, tail ≤.05 and the qualification controls below. The phases use shared origins for the hypothesized model. The shifted draws supply a conditional reference for common origin from the same registered labels. They are neither new registrations nor independent source texts.
- Exhaust all zero-, one- and two-row deletions, separately within P01–P09 and within P01–P18, for both periods. Check consistency afresh, with every physical edge retained as long as any enrolled row supports it. Record every deletion decision, forest rank and nonzero fundamental-cycle count, and independently replay all decisions and ranks. This is an exact robustness arm with 46 training and 172 full-atlas subsets per period. Held-out scores are never recalculated for a deletion-selected subset.
- Generate 24 supplied-mask plants, 12 at each period. Use the exact nine body lengths and all 18 atlas intervals, joining physical cells into source-equality components and retaining singleton cells. Draw an ordered mask by sampling distinct residues from 0–82. Draw a source rank for each component in first-cell order, uniformly from ranks that keep already assigned neighboring cells distinct in both the aligned and shifted frames. The distinct mask ranks prevent internal adjacent repeats in any component. The aligned plant encrypts under its supplied mask and common origin. The paired independent-origin control uses the same source and mask with an independently uniform offset 0 to period−1 per body. The paired false-copy arm relabels the aligned ciphertext by independent uniform permutations of the 83 ranks in each body. This preserves within-body equality patterns and adjacency while breaking shared source relations under the same supplied mask. Verify the copy and no-double invariants, count coincident source pairs in the false-copy control, and score all arms without supplied masks. Use separate Python `random.Random` streams seeded with the string `W290|primary-v1|purpose|case` for `mask`, `source`, `origin`, `relabel` and `null`, cases 0–23 (17 first) with `eye` for the Eye null. Pair the null vectors across the three arms per case. Require the complete lead rule at the true period in at least 20/24 plants and at least 10/12 per period, with at most 2/24 lead calls in each control arm and exact independent replay. Report compatibility and coverage even if these thresholds fail.
- Run qualification before the primary Eye scoring. A completed, independently replayed dual contradiction gives NOTHING for the fixed premise, with any unpowered coverage reported separately. An otherwise compatible candidate with insufficient support or unsuccessful qualification remains UNCLEAR. SIGNAL requires the full lead rule. This is an equation test. It emits no recovered Eye mask, key or decoded text and assesses no owner recovery gate.

### Follow-up A — Find short independent witnesses and exact row withdrawal bounds

Fixed 2026-12-04T20:20:36Z after the fixed Eye result and before the additional computations. Keep the chart, geometry and periods. For training and the full atlas, enumerate every consistent row subset by building upward from the empty set and pruning a subset when one of its immediate predecessors was inconsistent. Recompute the signed test on each surviving candidate. Independently enumerate all masks after removing individually impossible rows and incompatible pairs, then use modular elimination on every remaining mask. Compare the entire consistent-subset family, prove the maximum retained row count, and report all maximum subsets. Any omitted registration survives if supported by a retained row. This is a retrospective compatibility bound. The original holdout stays fixed. Allow 180 seconds per exact route.

Separately, relax shared mask consistency to an unrestricted difference per unordered phase pair, imposing sign reversal and zero on diagonals. In each train/all-atlas bucket, the most frequent signed label maximizes retained edges, so the sum of nonmodal counts (and nonzero loops) is an exact withdrawal minimum for that relaxation and a lower bound for any mask. Verify with a directly indexed frequency table and check all physical pairs. On training, search for the first 3-edge then 4-edge simple phase cycle, if needed, that has a nonzero signed sum, disjoint physical endpoints, distinct supporting rows and at least two panel pairs. Independently check every term in physical coordinates. If no such witness exists in this menu, retain the original graph certificate.

### Follow-up B — Separate chart, clock and literal-copy assumptions

Fixed 2026-12-04T20:20:36Z before testing any relaxed equations. Use the same periods, training and pooled geometry. Consider two mask layouts (one shared periodic mask or a separate periodic mask in each panel) and two source relations (equal ranks or one unconstrained constant source-rank difference for each entire atlas row). Use both the fixed sorted chart and a symbolic common chart over all 83 glyphs. This gives eight declared variants per period and scope. For a row-constant test, distinguish raw occurrences so every support of a physical pair gets its own row equation. For symbol charts, impose homogeneous linear relations with one variable per glyph and report only contradictions to injectivity. Never solve for a numerical chart, mask, row constants or plaintext. Independent panel masks include all possible per-panel origin shifts of a common mask. A nonzero reduced constant under the fixed chart excludes that relaxed system. If elimination forces two different glyph variables to be equal, provide a modular linear-combination certificate against every injective chart. A lack of such a forced equality leaves injective completion UNKNOWN. Verify ranks and alphabet equality classes via both tracked sparse reduction and dense modular elimination. Check each published certificate by directly summing the weighted physical equations to exactly the stated contradiction. Use these as deterministic constraints, with no tail or period nomination from the relaxation.

Control supplement fixed 2026-12-04T20:22:12Z before the relaxed-equation run. For each of the 24 primary plants at its supplied period, require every variant in both scopes to remain consistent with the fixed chart and to force no chart collision. For the 24 independent-origin controls at their supplied periods, require the independent-panel mask and equal-source variant to admit the known shared rank chart in both scopes. Its symbolic form must force no chart collision because the known chart is injective. Replay both controls by both elimination routes.

### Follow-up C — Check held-out sensitivity to one altered site

Fixed 2026-12-04T20:20:36Z before generating additional controls. Generate 24 new plants on the same atlas geometry with the same distribution and a distinct seed namespace. Pair each with a control that changes exactly one held-only ciphertext site on a forecastable pair, with the original training observations intact. Choose the first such site in natural coordinate order whose rank occurs only once within each atlas window containing it. Choose the least replacement rank permitted by the no-adjacent-repeat rule and absent from those windows. This preserves the equality pattern in every registered window. Use the unmodified plant to verify the intended source match and true period. Run the fixed two-period selector and origin null on both frames, with paired seeds, including on the untouched training set. Require all 24 original plants to pass at their true period and all 24 faults to produce a held forecast error and no eligible period. A case with no permitted alteration fails this finite stress qualification. Independently verify the selection and exact number of affected forecast comparisons by recomputing each from its physical pair and supplied mask.

The fresh streams are seeded with `W290|hold-fault-v1|purpose|case`, fixed 2026-12-04T20:24:44Z before generation, with the primary stream purposes and case ordering.

### Follow-up D — Test whether the chart-free contradiction survives copy repairs

Fixed 2026-12-04T20:26:46Z after the relaxed-equation result. Use B's strongest model, with independent panel masks, a constant per row and a symbolic injective chart. On all P01–P18 exhaust the same zero-, one- and two-row deletions at periods 17 and 34. Record exactly which deletions leave a forced glyph equality and verify the counts and first nontrivial witness by a dense route. Compare that chart-free robustness against B's fixed-chart variant on the same row deletions, using the same two independent reducers. If one condition survives and the other does not, report why the exclusion depends on the chart. No loss of a contradiction counts as evidence for a cipher.

Use the 246-pair [archived copy repair](../WINDOWIMPLY_20261128.md) as a separate prespecified sensitivity arm. Read only the exact stage-0 coordinate receipt `results/windowimply_2013_20261128/STAGE0.json` for the published spans and parent-coordinate mapping. Verify those parents against the P01–P18 atlas via the four-cell base trim and recorded endpoint releases, and validate the Cartesian chart injectivity of each repaired row and union of rows sharing a panel pair and offset. Repeat B's eight variants on the repaired training and full geometry. Verify all 246 directed pairs are contained in the original parents, the two eliminators agree, and every contradiction certificate replays at the checked physical coordinates. The repaired arm is descriptive, with no change to the original holdout or p-value.

### Follow-up E — Calibrate the row-withdrawal arm

Fixed 2026-12-04T20:27:54Z before testing synthetic row withdrawals. Apply the fixed two-period, zero-/one-/two-row deletion menus to all 72 sealed primary frames, with train and pooled scopes. At the supplied period every aligned plant must remain consistent under every deletion. Tabulate completeness and every consistency restoration in the false-copy and independent-origin arms. Replay decisions by rebuilding retained physical registrations and modular elimination.

Add two paired injections at the supplied period in each of the 24 plants. Require each affected site to be used by exactly one pooled coordinate pair and one training row, with the two sites belonging to distinct rows. Find the lexicographically first site pair for which each edge is still implied by clean paths whenever its supporting row is retained in any allowed deletion in either scope. To test that premise, remove both faultable edges from the graph and use connectivity only, including after planned row deletions. Change only the first site in arm one and both sites in arm two, using the least nonidentical rank that preserves no adjacent repeats. The subsequent system must be consistent if and only if the supporting rows of all altered edges are deleted. Independently reconstruct the selected graph paths by elimination of the literal pair equations, and verify both observed decisions and the expected criterion for every deletion. If the geometry cannot supply a qualified site pair, record the calibration as unpowered.

### Follow-up F — Find an endpoint-disjoint split with two independent panel pairs

Fixed 2026-12-04T20:31:48Z after the fixed split and repair audit, before computing new exposure totals. This is geometry only, with every glyph ignored. On the raw and repaired 18-row atlases, exhaust all 262,142 nonempty proper training subsets. A held edge remains available only if neither physical endpoint occurs in any training row. A pair with multiple registrations counts once. Use disjoint panel groups, meaning two unordered body pairs with four distinct bodies. The coverage objective is the largest possible smaller count in a pair of such groups. A geometry passes the stronger interpretation of the original power floor only if at least 12 edges can be held in each group and the training phases form one full connected component at the period in question.

Compute the coverage upper bound by counting available held edges for every training mask, first by enumerating the submasks allowed by each distinct pair and then independently by subset summation of its blocking-mask frequency table. Process qualifying scores in descending order and test full training-phase connectivity at periods 17 and 34. Among equal scores use the earliest numeric row mask. Report the exact maximum among full-connectivity splits, and a witness or an exact failure of the 12-per-group floor. Independently validate a winning split via literal atlas intervals, endpoint sets and incidence rank. This is a plan for what the atlas could support under a consistent model. It does not reselect the split or rescore the Eye labels.

### Follow-up G — Identify the row support of the relaxed period-34 contradiction

Fixed 2026-12-04T20:33:30Z after D. At period 34, with a symbolic chart, separate panel masks and row differences, D found no forced equality on the full atlas after deleting P11, deleting P15, or deleting P09 and P10 together. In this model, adding rows can only narrow the allowed chart projection. Therefore any retained set forcing a collision must contain P11 and P15 and at least one of P09 and P10. Test the two three-row sets defined by that necessary condition, using both reducers and replaying each equality certificate on the physical equations. If both triples force a collision, their upward closures give an exact classification of all 2^18 subsets for this particular obstruction. Confirm that classification on all 172 already-replayed withdrawal cases. If either triple lacks a collision, report just the necessary condition and each sufficient witness obtained. An unforced collision still leaves injective completion UNKNOWN.

## What was run

Python 3.9.6 standard library, from the repository root. Read only the published atlas, the two derived Eye files and the named stage-0 coordinate receipt for the repaired sensitivity. W129's parser supplied the primary atlas intervals and W267's loader checked both derived files. The independent replay reconstructed all 1,036 physical triangles, 3,108 eye orientations, and 1,027 body sites from their row layouts. It checked the fixed selector against brute force on 256 tiny systems and 1,521 predicted differences.

| Stage | Command after `python3 -B scripts/work/W290/` | Main and replay work |
| --- | --- | --- |
| Qualification | `periodic.py qualify`, then `replay.py calibration` | 24 plants, 48 controls, 14,328 shifted-origin draws over the two-period menu. 34.0 s and 82.5 s respectively. |
| Fixed Eye comparison | `periodic.py eye`, then `replay.py eye` | One train/hold split, 199 origin draws and 436 deletion decisions. The training receipt was sealed before held differences were scored. 1.0 s and 3.9 s respectively. |
| A | `withdrawals.py` | All consistent row subsets via two routes, exact parallel-edge withdrawal bounds and two physically disjoint triangle witnesses. 0.4 s. |
| B | `relaxations.py` | 32 Eye systems and 480 synthetic control systems, each reduced twice. 98.7 s. |
| C | `hold_fault.py` | 24 fresh cases and 24 matched faults, each with 199 paired origin draws and independent replay. 78.7 s. |
| D | `chart_robustness.py` | 344 relaxed-system withdrawal decisions and 32 repaired-atlas systems, checked by both reducers. 192.5 s. |
| E | `withdrawal_controls.py` | 31,392 ordinary and 10,464 known-fault deletion decisions, each independently reduced. 180.3 s. |
| F | `exposure.py` | 262,142 splits per geometry. Two routes agreed on 4,194,304 group counts, with literal replay of all 75 rank decisions through the optima. 18.9 s. |
| G | `row_support.py` | Two triple certificates and the exact monotone classification of all 262,144 retained-row sets. 0.3 s. |

The later ledger search also found step 1854. It makes glyphs the graph vertices and uses clock displacements as edge weights under a common deck advance. W290 makes the phases the vertices and uses observed rank differences as weights. Step 1854's Eye score stayed closed after its plant calibration failed. [Step 1854](../ADVCYCLE_20261126.md)

For A, an import initially selected W267's replay module. For B, the PATH Python lacked NumPy and the standard-library port initially stopped on a locally shadowed name. For C, two replay calls needed the JSON-normalized forms of tuples. The corrected launches completed with the same protocols, controls and thresholds.

The 12 compact receipts total 401,634 bytes. The largest is 151,725 bytes.

## Results

### Fixed comparison

Training enrolled 248 distinct pairs using 264 sites. The physical mask removed 214 of 267 raw held pairs. The remaining 53 distinct pairs were E4/W4 (6), E4/E5 (11), and W4/E5 (36). All 53 were connected in both period graphs. Under the frozen pooled interpretation, that geometry clears the 12-pair coverage floor across at least two panel pairs. If 12 pairs were required in each of two panel pairs, this split could never reach it because the second-largest group contains 11. Across the unmasked full atlas, 515 registrations reduced to 365 distinct pairs. [Training seal](../../results/work/W290/eye_train_seal.json) · [Eye and deletion receipt](../../results/work/W290/eye.json)

| Period | Independent training edges | Fundamental cycles | Nonzero sums | Connected held pairs | Checked predictions |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 17 | 16 | 232 | 229 | 53 | 0 |
| 34 | 33 | 215 | 214 | 53 | 0 |

The first signed witness summed to 69 mod 83 on 17 edges in P01 for period 17. The first period-34 witness summed to 60 on nine edges across P01–P02. The independent replay verified their phases, signed sums, atlas provenance and rendered triangle coordinates. Both the actual input and all 199 shifted packets fell below the selector's eligibility floor. The inclusive selector tail was therefore 200/200. The exact contradictions follow from the signed cycle sums. No readable output was selected. [Physical and modular replay](../../results/work/W290/replay_eye.json)

Every aligned control correctly nominated the supplied period and predicted all 53 held differences. Both periods were eligible on the 12 period-17 plants, so the shorter-period tie rule chose 17. Only 34 was eligible on its 12 plants. Each plant's inclusive tail was 1/200. Neither the 24 false-copy controls nor the 24 independent-origin controls was training-compatible at either period. The false-copy arm preserved within-panel equality patterns and adjacency and left 2–8 coincidental equal-source pairs out of 365 per case. Plants and their controls used the same registrations. The observed Eye isomorph patterns remain outside that calibration. [Matched plants and controls](../../results/work/W290/calibration.json) · [Independent replay](../../results/work/W290/replay_calibration.json)

### A. Withdrawal bounds and independent cycles

| Period | Scope | Consistent out of frozen deletion menu | Minimum nonzero sums after ≤2 row deletions | Maximum rows kept after any deletion | Minimum pair withdrawals even with an independent difference per phase pair |
| ---: | --- | ---: | ---: | ---: | ---: |
| 17 | Training | 0/46 | 167 | 0/9 | 154/248 |
| 17 | Full atlas | 0/172 | 283 | 0/18 | 234/365 |
| 34 | Training | 0/46 | 152 | 1/9 | 67/248 |
| 34 | Full atlas | 0/172 | 269 | 3/18 | 114/365 |

The nonzero-cycle counts use the frozen edge order. The exact rejection does not depend on that order. Across the full atlas at 34, the 21 nonempty consistent subsets were 16 singletons, four pairs, and the sole triple P12–P14. Its 32 distinct pairs all belong to the same E4→E5 offset +1 alignment. At 17 the consistent family contained only the empty set.

The period-17 graph has a triangle through phases 0→5→14→0 on P01, P02 and P09, with signed differences 46, 36 and 44 summing to 43 mod 83. At 34 the triangle 0→22→12→0 uses P01, P04 and P07 with signed differences 46, 25 and 33 summing to 21. Within each triangle all six physical sites are distinct and the three observations have distinct panel pairs. [Subset census and shortest witnesses](../../results/work/W290/withdrawals.json)

### B. Allow alternative charts, origins and row differences

With the sorted chart, all four mask/source combinations were inconsistent at both periods and both scopes. With a symbolic chart, the shared-mask equations at both periods forced at least 75 distinct glyphs to share one rank in training, even after allowing a constant source difference in each row. At 17, independent panel masks still forced 74 glyphs to collide in training and 80 in the complete atlas, with or without row differences. At 34 the independent-panel training systems produced no forced chart collision. On the full atlas both forced glyphs 13 and 60 to have the same rank.

For period 34 with separate panel masks and row differences, the following weighted differences cancel every mask phase and every row constant. The remaining expression is the rank of glyph 60 minus the rank of glyph 13. Injectivity makes it nonzero.

| Row | Sign | Left body cell and glyph | Right body cell and glyph |
| --- | ---: | --- | --- |
| P09 | − | E4 67 (79) | W4 70 (63) |
| P09 | + | E4 100 (13) | W4 103 (60) |
| P11 | − | E4 66 (26) | E5 67 (54) |
| P11 | + | E4 67 (79) | E5 68 (9) |
| P15 | + | W4 69 (26) | E5 67 (54) |
| P15 | − | W4 70 (63) | E5 68 (9) |

Both modular reducers agreed on the class of every forced equality. Summing each certificate directly from the physical equations gave the stated collision or reduced constant. All 384 aligned-plant system checks remained legal. All 96 independent-origin checks passed when given independent panel masks, as expected from their generating law. [Relaxed equations and coordinate certificates](../../results/work/W290/relaxations.json)

### C. One held-only fault

All 24 fresh aligned plants selected the true period, with 53/53 held predictions and a 1/200 tail. In each paired arm, preserving every atlas window equality pattern and changing one physically held-only glyph left training unchanged, spoiled exactly one of the 53 true-period forecasts and removed every nomination. Both routes agreed on all 9,552 shifted-selector outcomes. [Held faults and replay](../../results/work/W290/hold_fault.json)

### D. Dependence on the atlas copy premises

Allowing independent panel masks and row differences with the fixed chart gave 0/172 consistent deletion sets at each period. Allowing an arbitrary chart as well, every period-17 deletion still forced a glyph equality. At period 34 this held for 136/172 deletion sets. The obstruction disappeared on deleting P11 or P15, or on deleting P09 and P10 together. Any further permissible deletion of those failing sets also removed the obstruction.

The archived repair retained 246 distinct pairs, 153 in P01–P09. All 18 parent mappings and 12 same-alignment unions verified. The shared periodic mask still forced an injectivity contradiction at both periods under either source relation. On the full repaired atlas, 78 glyphs were forced to share a rank in each shared-mask symbolic branch. The independent-mask symbolic branches forced no rank equality on the repaired geometry. Their injective completion is UNKNOWN. With the fixed sorted chart, every repaired variant still contained a contradiction. [Repaired and withdrawal sensitivity](../../results/work/W290/chart_robustness.json)

### E. Known errors in the row-withdrawal arm

All 24 supplied-period plants passed every deletion. The paired false-copy and independent-origin controls remained inconsistent under every deletion at both periods. The one-fault arms changed E1 cell 52 in P01. The two-fault arms also changed W1 cell 28 in P03. The phase path required for each retained faulty edge could be certified without using either faultable edge. Every observed decision matched the rule that all affected rows must be deleted. In each one-fault arm that produced nine consistent training subsets and 18 consistent pooled subsets. In each two-fault arm it produced one consistent subset in each scope. [Row-withdrawal calibration](../../results/work/W290/withdrawal_controls.json)

### F. Coverage of a stronger held-out split

The objective was the smaller number of physically held-out pairs in two disjoint panel groups. The exact geometric optima use W1/E2 and W4/E5 throughout. The original Eye equations and selector were never rerun on these splits.

| Geometry | Period | Training rows | Eligible geometry in W1/E2 | Eligible geometry in W4/E5 | Smaller count |
| --- | ---: | --- | ---: | ---: | ---: |
| Raw | 17 | P06 | 105 | 68 | 68 |
| Raw | 34 | P01, P06 | 67 | 68 | 67 |
| Repaired | 17 | P01 | 51 | 52 | 51 |
| Repaired | 34 | P01, P12, P13 | 51 | 35 | 35 |

The optimistic bound that ignores training-phase connectivity was 68 on the raw atlas and 52 on the repaired atlas. All four exact optima clear the stronger floor of 12 per panel pair. The counts measure exposure under a consistent training system. [Exact coverage census](../../results/work/W290/exposure.json)

### G. Exact row support of the relaxed period-34 contradiction

Both triples P09/P11/P15 and P10/P11/P15 forced glyphs 13 and 60 to have the same rank, using six physical terms each. A retained subset forces a chart equality in this model exactly when it contains P11 and P15 and at least one of P09 and P10. Necessity follows from the three deletion cases that lost all forced equalities, and sufficiency follows from the two validated triples. That classifies all 262,144 row subsets. 49,152 force an equality and 212,992 leave injective completion unresolved. The classification agrees with all 172 small-withdrawal outcomes. [Triple certificates](../../results/work/W290/row_support.json)

## Limits

The atlas registers equality patterns in ciphertext. Its aligned cells are assumptions about equal source ranks in the primary test and constant source-rank differences in the designated relaxation. The proof rejects those equations at the tested periods under the stated premises. It leaves changing source differences within a row, other clocks and nonadditive ciphers open. Real copy correctness and plaintext remain unknown. The origin null conditions on all registered labels and this fixed menu, so it supplies no new frequency result about period 17. No mask, rank chart or plaintext was recovered on Eye input and the owner gate was outside scope.

## Next

The finite period menu, stronger chart and source assumptions, exact row supports, fault controls and alternate coverage were exhausted before the hour. The next useful evidence requires independent support for the source registrations.

- Given a new set of independently justified copies, freeze the rank-difference rule and use two physically disjoint panel pairs with at least 12 predictions each. Budget 60–80 minutes for registration, qualification and replay.

WORK_SUMMARY id=W290 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
