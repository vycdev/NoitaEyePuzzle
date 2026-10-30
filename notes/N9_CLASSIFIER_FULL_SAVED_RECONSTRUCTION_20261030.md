# Saved N9 catalogue reconstruction, step 468

The 20 saved synthetic packets yield three NOISE and one DISCOVERY in the eight-seed miss catalogue, 7/8 successful development plants with one UNRESOLVED, and 3/4 successful rung plants with four completed null rejections. No readable text appeared. This is a reconstruction of saved synthetic candidates; it is not an Eye fit, a fresh solver run, a complete N9 posterior, or recovery-gate credit.

**Procedural limitation:** the producer report's outcomes were exposed before the new freeze. The frozen metadata selector subsequently mixed planted-ball mass with planted-class conditional mass, and the frozen stopping diagnostic returned an undefined probability when any resample had zero total weight. After seeing the sealed comparison, an explicit field binding and a stopping-event supplement were written and tested, without changing the frozen pooling engine. This is a post-comparison repair of the consuming workflow, contrary to the requested pre-comparison repair/freeze sequence. The original frozen outputs remain preserved; the corrected results below are reproducible but do **not** have the requested clean prevalidated, blinded status. That sequencing cannot be restored for these exposed cases.

## Results

| Tag | Seeds | Classes (+) | Agreement | Stop | Result |
|---:|---:|---:|---:|---:|---|
| 289100001 | 8 | 648 (141) | 3 | 4 | NOISE |
| 289100003 | 8 | 648 (201) | 2 | 4 | NOISE |
| 289100005 | 8 | 648 (297) | 4 | 4 | NOISE |
| 289100007 | 8 | 0 (0) | undefined | 4 | DISCOVERY |
| 349200000 | 2 | 648 (141) | 2 | 2 | SUCCESS |
| 349200001 | 2 | 648 (27) | 2 | 2 | SUCCESS |
| 349200002 | 2 | 648 (171) | 2 | 2 | SUCCESS |
| 349200003 | 2 | 648 (189) | 2 | 2 | SUCCESS |
| 349200004 | 2 | 648 (141) | 2 | 2 | UNRESOLVED |
| 349200005 | 2 | 1 (1) | 2 | 2 | SUCCESS |
| 349200006 | 4 | 648 (237) | 2 | 4 | SUCCESS |
| 349200007 | 2 | 648 (78) | 2 | 2 | SUCCESS |
| 349300000 | 4 | 0 (0) | undefined | 4 | DISCOVERY |
| 349300001 | 2 | 2 (2) | 2 | 2 | SUCCESS |
| 349300002 | 4 | 2 (2) | 2 | 4 | SUCCESS |
| 349300003 | 2 | 648 (66) | 2 | 2 | SUCCESS |
| 349300004 | 4 | 0 (0) | undefined | 4 | NULL_REJECTION |
| 349300005 | 4 | 0 (0) | undefined | 4 | NULL_REJECTION |
| 349300006 | 4 | 0 (0) | undefined | 4 | NULL_REJECTION |
| 349300007 | 4 | 0 (0) | undefined | 4 | NULL_REJECTION |

Classes are all discovered anonymous strings; parentheses count positive-weight candidates. Agreement compares the whole radius-nine neighborhoods, not centre hashes. The four historical eight-seed rows are retrospectively evaluated under the min-two/max-four rule; they were actually run for eight seeds and their unrun-counterfactual paths are not invented. The 16 development/rung rows use their actually retained seed counts. Nine of the 20 stop at two seeds; eleven reach four. Every recorded development/rung stopping probability agrees with the supplemental census. Empty resamples have undefined normalized posterior and count as non-wins for the producer's stopping-event probability. For 349300002 this gives 0.75, 19/27 and 0.9375 at 2/3/4 seeds, with 1/4, 8/27 and 16/256 resamples respectively having undefined normalization. The five completely empty rung catalogues have no selected centre and reach the cap; four are completed null rejections, not whole-pipeline timeouts. The separate empty miss and the empty rung plant are DISCOVERY, not evidence of a zero complete posterior.

The three nonempty miss cases have one class each compatible with **both** shared historical plant scalars, and all eight development cases also have one. The failed development case is coarse POSTERIOR and remains UNRESOLVED under the two-seed rule, despite a positive bootstrap gap. Rung plant conditional/posterior scalars are not present in the retained rung summary, so plant-compatible candidate identities there remain unknown. Published distances, planted-class-discovered flags, plant scalars, reversals and residual-equivalence certificate status are shared grading inputs, not independently reconstructed plaintext truth. No alternative was chosen using a known target interval.

| Miss tag | Pooled agreement | Selected-minus-plant gap | Bootstrap 95% interval | Historical label |
|---:|---:|---:|---|---|
| 289100001 | 3/8 | 0.105864 | [0.060154, 0.149030] | NOISE |
| 289100003 | 2/8 | 0.044376 | [0.033897, 0.055696] | NOISE |
| 289100005 | 4/8 | 0.559876 | [0.524298, 0.598285] | NOISE |
| 289100007 | undefined | undefined | undefined | DISCOVERY |

All four labels agree with step 423. For the three nonempty rows, selected and per-seed centre hashes, draw counts, discovered/positive class counts, compatible counts and agreement match; gap values agree at displayed precision and interval endpoints differ by at most 1.11e-16. The empty row's hashes, draws, counts and label match; 423 records agreement as zero whereas this reconstruction marks it undefined because no ball exists. The producer's own labels also agree where supplied. These diagnostic labels do not prove causal sampling noise, information loss, or the full posterior.

## Methods and controls

The 146 authentication checks cover 114 distinct input, aggregate and candidate constituent files and all match the sealed hashes/manifest. The exporter reads only the allowlisted candidate records, supplied ciphertext and parameters; no evaluator answers or native truth packets are used. Candidate strings are canonicalized over three classes, and distances use all six global namings over 476 cells (radius nine). Two separate distance implementations agree on artificial permutations. Exact `Fraction` pooling uses source times the draw-weighted conditional mean; missing classes contribute zero. Positive-weight discovered centres maximize exact ball mass with lexicographic ties. Whole-seed resampling holds the selected and compatible-plant centres fixed, multiplies each original draw count by its resampling multiplicity, and uses 6,435 count vectors representing 8^8 ordered samples; expanded-order quantiles use linear interpolation. Floating bootstrap results are diagnostics over discovered classes.

Artificial controls cover empty and zero denominators, absent/present plant, six namings, unequal draws, missing/duplicate classes and seeds, same-ball distinct-centre ties, 2/3/4/8 seeds, early and capped stopping, positive/zero/missing lower bounds, precedence, rehashed altered fraction/report/certificate fields, and an artificial 20-packet gap change that changes the final label. Ordered four-seed enumeration checks unequal-draw rational gap quantiles. Independent physical controls detect changed ciphertext, action, pair and partition. These controls passed before the initial freeze except the empty-resample stopping-event supplement and explicit metadata binding described above; their post-seal tests cannot retroactively satisfy the requested ordering.

The supplied candidate witnesses independently pass legal physical re-encryption for 48/48 retained seed witnesses and 11/11 retained aggregate witnesses. All 11 aggregate selected centres match independently pooled centres. This verifies the supplied selected witness against its supplied ciphertext, not the second witness or historical planted plaintext; residual-equivalence and accuracy grading remain shared metadata. A missing witness is not treated as a failed replay or a completed null rejection.

The candidate-only pilot covered a nonempty miss, the empty miss and a two-seed development packet, including an empty-directory replay. All seven pilot artifacts matched. Its conservative doubled 20-packet forecast plus the 900-second reserve was 1,147 seconds against 10,237 seconds remaining. The complete empty-storage reconstruction matched 48/48 export, pool, comparison, supplemental stopping and prose artifacts byte for byte. Per-seed draws, centres, ball hashes and candidate replay statuses are in [PER_SEED.json](../results/n9_classifier_full_saved_reconstruction_20261030/PER_SEED.json); [TABLE.json](../results/n9_classifier_full_saved_reconstruction_20261030/TABLE.json) contains the stopping and comparison receipts. Full ignored files and hashes are in the bulk manifest.

## Reproduction and boundary

Start: 2026-10-30 03:47:18 UTC; this Mac is specified never to sleep, so UTC elapsed is a conservative awake measure. One worker and one numerical thread were used. The frozen consumer pins, protocol pins, export seal, pool seal, pilot and rebuild receipts are in the owned results directory. The exact command sequence is in [REPRODUCE.md](../results/n9_classifier_full_saved_reconstruction_20261030/REPRODUCE.md). The post-seal binding and stopping supplements are retained separately from the frozen code and explicitly labeled as late. No Eye data, private fixture, answer packet, game, login, installation, external post, unrelated process or system setting was accessed or changed. Shared ledgers and research maps were not edited. The owner gate and the producer's gate remain unchanged.
