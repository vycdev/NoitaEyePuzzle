# W376 — Test phase pooling when panel clocks start at different points (Codex worker, GPT-6.2 Sol, 2026-12-05 05:16:52–06:13:40 UTC)

## Result

With panel starts hidden, pooling improved held-out prediction by 0.146 nats per glyph in English and 0.196 in Finnish. Both Euler controls lost accuracy.
English reached 12 correct pairs in 6 of 12 packets and Finnish in 10 of 12. The frozen bilingual benchmark required 8 of 12 in each edition.
Fitting on more cells recovered the needed pairs on fresh plants in both editions. A separate six-panel experiment also predicted untouched glyphs in three newly registered panels.
All 48 clock-preserving controls with entirely distinct shifts improved prediction. Pairing accuracy and prediction gain measure different properties.
The work used synthetic packets only. It yielded no plaintext, Eye-data result or owner recovery-gate credit.

## Test as fixed before running

Fixed 2026-12-05T05:18:14Z. The targeted checks of `notes/IDEAS.md` and `data/research-map.json` found I2257-11 and clock or offset studies, with no completed mixed-start pooling test. W276 distinguished selected 17- and 34-phase plants. W350 C inferred the perfect matching under common resets, with six training panels and three untouched panels. W376 withholds the start of eight panels and assigns untouched cells within every panel. [W276](WORK_W276.md) · [W350](WORK_W350.md)

- Use only the named local English and Finnish Gutenberg Kalevala editions, 5186 and 7000, as message inputs. Use W350's normalization and canonical nine panel lengths 98, 102, 117, 101, 136, 123, 118, 119, 113, in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. The first framed cell is the external glyph 66. At zero-based framed cell j ≥ 1, use phase (j−1+start) modulo 34. Shuffle 34 phases into 17 pairs, sample 17 distinct shifts without replacement from 0–82 and shuffle one hidden glyph permutation. Set E1's start to zero and draw the other eight jointly by a uniform nonzero 8-bit mask, with high bit for W1 and low bit for E5. Adjacent equal ciphertext glyphs, including across the frame/body boundary, are illegal. Require all 83 glyphs among the encrypted cells alone.
- Draw 12 packets per edition, indices 0–11, from whole normalized runos X–XVI. For each proposal assign a uniformly sampled rune to each panel with replacement because there are seven runes and nine panels. Draw one uniform legal start within its assigned rune, excluding intervals overlapping either the earlier accepted cohort or the earlier panels of the same proposal. Discard the whole proposal if a panel has empty support or the full palette fails. Keep the first qualifying proposal out of attempts 1–256 and retain caps. The seed syntax is Python `random.Random` on W350's pipe-delimited strings, namespace `W376|primary`, with language, index, attempt and purpose fields. Use purpose names `phase-pairs`, `shifts`, `glyph-order`, `phase-mask`, `runes` and `start|<body>`. These are fresh draws with disjoint intervals within each edition's W376 cohort. Historical answer windows are outside the inputs.
- Generate one ordinary endpoint-fixed Euler twin per packet using W350's sampler, which preserves framed cells 1–24, endpoints and the complete directed glyph bigram multiset in every panel. Keep identity draws per body and require at least one changed cell per packet. Seed each body as `W376|primary|<edition>|<index>|euler|<body>`. Failure to sample or a completely identical twin makes that pair incomplete.
- Mask the first 24 framed positions. In each remaining suffix of length s, train on the first floor(s/2) cells and score the remaining cells. Training-only selection uses W350's add-one log gain of pooled versus two separate phase columns, extended to nine leave-one-panel-out folds on the training halves. For any proposed start mask, assign training glyphs using its phase origins. For every unordered phase pair, sum both directions' validation log gains over all nine folds, then multiply by 1,000,000 and round to the nearest integer, ties to even. Maximize the sum of those weights over all perfect matchings and all 256 masks, including common reset. Break ties by the lexicographically smallest nine starts, then the lexicographically smallest sorted list of sorted phase pairs. Use the W350 matching and directed-assignment upper bounds. Cap the parent and child CPU at 75 seconds per arm, 150 per matched pair, with no budget borrowing. A capped optimum remains UNKNOWN.
- Seal the training choices under opaque tickets before reading any scoring halves. Score both the selected grouping and add-one separate histograms under the selected starts, with no refit beyond accumulating all training counts. After sealing those scores, evaluate the supplied-start and supplied-pair benchmark on the plant and twin against separate histograms with the supplied starts. Compute the mean gain per glyph within each packet, then weight packets equally within each edition. Report start hits out of eight, exact starts, number of true phase pairs, and exact matching without requiring exact starts for the pairing count. The predicted phase coordinates are those anchored by E1.
- Qualify only when every pair completes and both independent audits pass, each edition has at least 8 of 12 plants with at least 12 of 17 true pairs, each edition's mean plant held-out gain is at least +0.02 nats per glyph, and each edition's mean Euler gain is strictly below +0.02. Report all four means and supplied-component benchmarks. The menu comprises 256 starts, 561 edges per start and 33!! possible perfect matchings per start. This is a fixed synthetic benchmark without a p-value. Report an incomplete grade as UNCLEAR and retain completed evidence. Verify all 256 masks on exhaustive tiny matchings, independently rebuild selected histograms and scores, certify global search bounds and replay full plant wires and matched Euler invariants.

Inputs are the specified queue entry, instructions, brief and conventions, targeted ledger and map lines, the W276 and W350 notes, the W350 helpers and their local dependencies, and the two public editions. The owned paths are this note and `scripts/work/W376/`, `results/work/W376/` and `generated/work_W376/`. Synthetic only. Neither derived Eye file is an input, and this work carries no owner-gate credit.

Audit correction at 2026-12-05T05:26:36Z. The replay encountered a split certificate for an induced subproblem while checking lexicographic ties. The certificate uses local vertex indices. The verifier now rebuilds that induced matrix before checking it. Generation, choices and scores were already sealed and are reused as written.

## Follow-up A — Isolate starts, pairing and the reference panel

Fixed 2026-12-05T05:24:33Z before the primary audit. Reuse the primary training and holdout halves solely for this paired diagnosis. Once the primary choices and scores are sealed, run the same training criterion in three menus on each plant and twin. In the first, force common reset and infer the matching. In the second, supply the true starts and infer the matching. In the third, supply the true matching and infer starts over all 256 masks. Retain lexicographic ties and the 75 CPU-second cap per ticket across these extra selections. Seal the three choices before scoring them. Independently check all matching and mask bounds and all reported scores. Compare mean absolute held-out pooled log probability across the menus and against the primary joint estimate and fully supplied benchmark. Report the change for each edition and the number of cases improved, with no new pass cutoff or effect on the primary grade.

For the reference-panel check, flip the eight non-E1 starts of the primary trained selection and rotate both endpoints of every selected phase pair by 17 modulo 34. Exclude E1 from fitting and scoring and require an exact symbolic score tie on every ticket. Including E1, measure the absolute predictive difference between the two prescribed orientations. Report exact starts and pairing with and without allowing this single simultaneous reflection on the eight other panels. The latter is a diagnostic of relative starts, and the primary grade continues to use the original anchored chart.

Audit correction at 2026-12-05T05:32:28Z. Applied the same local-index fix to the separate component auditor and reran it against its already sealed choices. The first launch had also needed an import-order fix so that the local replay module took precedence over the same basename in a W350 dependency. That first launch stopped before selecting or scoring.

## Follow-up B — Keep the clock and source while removing exact shift ties

Fixed 2026-12-05T05:27:01Z. The ordinary Euler null can erase phase-specific distributions as well as equality of shifts. Use 12 fresh matched triples per edition in whole runos XVII–XXIII with joint legality across all three arms. Use the same dimensions, naming permutation, start mask, source windows and paired phase scaffold in each triple. Choose 17 anchor shifts uniformly among the 17-subsets of the 83-cycle with no cyclic neighbors, then uniformly order them and assign one per scaffold pair. The paired arm assigns each anchor to both phases. The neighboring-shift arm assigns the anchor to the first phase in the drawn pair and anchor +1 modulo 83 to the second. The third arm independently draws and assigns 34 distinct shifts uniformly, in increasing phase-index order. All 34 shifts are distinct in both control arms, including at the circular boundary. Draw the uniform anchor set by conditioning on whether it includes zero, which has probability 17/83. Compress the remaining line segment by removing one cell per required gap, sample uniformly, then expand the gaps.

Use the `W376|distinct-shifts` namespace, indices 0–11 per edition and the primary proposal purposes, replacing `shifts` with `anchors` and `distinct-shifts`. Enforce all three arms' frame/no-double constraints before a uniform start draw in that rune, and require full palette in each arm after drawing the windows. Use the same 256-proposal cap. Apply the unchanged joint selector and split under opaque tickets with 75 CPU seconds per arm, and seal the choices and holdout scores before revealing the arms. Replay window selection and every wire, verify the number of distinct shifts and rebuild all selection certificates and scores. The matched paired arm is informative for this comparison only if it meets the primary plant gain and true-pair criteria in both editions. Call a distinct-shift control a predictive alias in an edition only if its mean held-out gain reaches +0.02 in that edition. Report recovery of the nominated scaffold in all three arms and distinguish it from recovery of equal shifts. Neither control alters the primary grade.

## Follow-up C — Vary training exposure while holding the scored cells fixed

Fixed 2026-12-05T05:29:53Z after the primary audit. English failed the pairing threshold even though the fitted distributions improved prediction. Test whether more observations per phase improve attribution with the chart, languages and scoring cells held fixed. Draw 16 fresh packets per edition from whole runos XXIV–XXX and match each with its ordinary endpoint-fixed Euler twin. Reuse the primary generator, mapping local rune slots 10–16 to actual runos 24–30 and using language seed tag `exposure-EN` or `exposure-FI` under `W376|primary`. Use the usual 256-proposal cap, conditioning, within-cohort source disjointness and Euler cap. For a suffix of length s after the 24-cell frame mask, fit on the first floor(s/4), floor(s/2), or floor(3s/4) cells. Score the final s−floor(3s/4) cells at every dose. Cells between a training prefix and that final suffix are withheld from both fitting and scoring. Use the same selection, tie rules and 75 CPU seconds per arm at each dose. Limit aggregate selection CPU to 3,000 seconds and retain all caps. Seal all selections and then all scores.

Each dose meets the extension benchmark only with 16 completed plants and 16 twins per edition, at least 11 of 16 plants per edition reaching 12 correct pairs, mean selected gain ≥+0.02 per edition, and mean Euler gain below +0.02 per edition. Attribute an exposure gain in pair recovery to the tested cohort only if the three-quarter menu improves the number of English successes by at least 3 over the one-half menu. Report all paired changes in pair counts, start hits and predictive gain, including the supplied-component benchmark. The independent replay will check all three menus, the common untouched cells and the physical framing. Treat this as a fresh extension with a different scoring suffix, regardless of its grade.

## Follow-up D — Test whether smoothing can explain the predictive gain

Fixed 2026-12-05T05:32:46Z after the primary audit. Reuse its sealed starts and matching on the original halves to ask whether a less strongly smoothed separate-column baseline accounts for the gain. With those starts fixed, train both predictors by nine leave-one-panel-out folds on the original training halves. For each phase r use counts `c_r + w*c_partner` and a symmetric add-a prior. The separate predictor tests seven a values, `{1/8,1/4,1/2,1,2,4,8}`, with w=0. The adaptive predictor tests all 35 combinations of those a values and `w in {0,1/4,1/2,3/4,1}`. Break ties by lower w then lower a. Seal selections before using scoring halves. Report each edition's held-out gain of the adaptive predictor against its tuned separate baseline, with the primary +0.02 threshold as a descriptive comparison. Apply the same training menu on the Euler twins. Retain the original primary result and treat these selections as a secondary comparison on the same cohort.

Also rank the 17 selected edges by their lowest two-edge exchange cost under the selected start mask's frozen integer weights, with ties by the increasing unordered edge. Keep the 12 largest costs before opening any truth. Report their precision versus all 17 and a uniform 12-edge subset's conditional mean. On the untouched halves, break the original add-one gain into each cell's contribution, including the normalization penalty, and aggregate by whether its selected edge is true and whether training saw that glyph in its own phase or the partner phase. Declare the cost ranking informative for this cohort only if the top 12 improve precision by at least five percentage points in each edition. Replay all training selections, rankings and holdout contributions with a separate histogram implementation.

Audit correction at 2026-12-05T05:38:24Z. Added a missing collection import used by the contribution report. The training choices and held-out scores were already sealed and are reused as written.

## Follow-up E — Carry a learned grouping to unseen panels

Fixed 2026-12-05T05:35:08Z after the ablation audit. Supplying the grouping recovered all primary starts in both editions. Test if learning the grouping on six panels makes it possible to register the other three without refitting. Draw 16 fresh packets per edition from whole runos XXXI–XXXVII with the primary generator, mapping local rune slots 10–16 to actual runos 31–37 and using language seed tag `transfer-EN` or `transfer-FI` under `W376|primary`. Preserve the usual primary caps, disjointness, eligibility and Euler twins. Train the grouping on the complete masked suffixes of E1 through W3. Apply the same add-one leave-one-panel-out criterion on those six panels, maximizing over 32 anchored start masks and the exact 17-pair matching. Freeze the resulting grouping, starts and histograms before reading the other three panels.

For each unseen panel, at fixed prefix widths 0, 8, 24 and its complete first-half length, pick between starts 0 and 17 by the sum of pooled predictive log probabilities on just that prefix, ties to 0. Fit no counts to the scored panels. Score every second-half cell of the unseen panels with the same pooled probabilities and with separate probabilities at the same chosen start. Also register with separate probabilities and measure its absolute score. Use width 24 as the single qualification setting. Each edition must have 16 completed plants and twins, ≥11/16 plants with ≥12 correct pairs, ≥32/48 correct starts on the three unseen panels, mean held-out pooled gain ≥+0.02 and mean twin gain below +0.02. Report all four widths, the supplied-start/pairing ceiling, both absolute scores and registration rates by true phase. Cap selection at 75 CPU seconds per arm. Seal grouping before exposing registration prefixes, seal registrations before exposing scored halves, and independently replay all stages and framing. This tests a stronger transfer setting and has no effect on the primary grade.

## Follow-up F — Explain pooling gains in the absence of equal shifts

Fixed 2026-12-05T05:38:43Z after B showed that all of its distinct-shift controls exceeded +0.02. Reuse those sealed B packets and choices. Repeat D's training-only seven-prior separate and 35-rule adaptive comparison on all three B arms, with the same tie rules and separate selection and score seals. Report whether each distinct control's mean predictive gain stays at or above +0.02 after smoothing is tuned in both predictors. This compares the two fixed predictor families on the same held-out cells.

Separately, obtain a fixed source rank frequency vector from entire normalized runos XXXVIII–XLIV of each edition. After sealing the tuned scores, use the known synthetic shift and naming chart to project that vector into each fitted phase, mixing true phases according to their position counts in that fitted phase. Build distinct projections for training and held-out exposures. Compare the selected matching's average Jensen–Shannon divergence between its training phase marginals with 39 uniform random perfect matchings at the same fitted starts. Use the same random matching menu across the three members of a triple, sampled by `W376|shape|<edition>|<index>|<matching-index>`. Call the frequency-similarity ranking frequent for an arm if the inclusive rank of the selected matching is 1 or 2 of 40 in ≥8 of 12 packets in each edition. Also compute the expected original add-one gain under the projected held-out marginals and compare it with the measured gain. Treat those projections as explanatory approximations because the source windows were conditioned on the chart's no-double and palette requirements. Independently rebuild the mixture by literal cell positions and deck rotations and verify the divergence by the entropy identity. The random comparison is descriptive and carries no Eye-data significance claim.

## Follow-up G — Screen exact sharing against clock-preserving controls on fresh packets

Fixed 2026-12-05T05:42:33Z after B and before computing this discrepancy. Predictive gain can reward approximate sharing. Test whether pairing is supported by a small cross-split discrepancy between the two held-out phase histograms. Keep B's train-only starts and pairing selector. Independently normalize the untouched phase histograms for the even-indexed and odd-indexed panels (E1,E2,E3,E4,E5 and W1,W2,W3,W4). For each inferred pair `(r,s)`, take the inner product of `p_even(r)−p_even(s)` with `p_odd(r)−p_odd(s)`, then average over 17 pairs. Both halves must expose every phase. This cross-product estimates squared distribution distance under independent sampling of the two panel groups. Treat its finite-sample behavior as conditional on the matched corpus draws and fitting procedure.

Use B solely for calibration of this discrepancy. In each edition set the threshold to the smaller of the two third-smallest discrepancies from the neighboring and unrelated distinct-shift arms. Require discrepancy strictly below that threshold and original held-out gain ≥+0.02 to call a packet. Freeze the thresholds and SHA-256 receipt before new draws. Generate 12 fresh matched triples per edition in whole runos XLIV–L using the B generator, mapping local rune slots 17–23 to actual runos 44–50 and using language seed tag `congruence-EN` or `congruence-FI` under `W376|distinct-shifts`. For each triple add the usual endpoint-fixed Euler twin of the paired arm with the same tag. Keep the 256-proposal cap, start laws, legal shared source windows, full-palette conditioning, 75 CPU seconds per arm, and two-stage scoring. Seal scores and discrepancies before revealing the arms. Require ≥8/12 paired calls per edition and ≤2/12 calls in each of the three control arms, all completed and independently verified. Report each discrepancy range and each rejection condition separately on both cohorts. Rebuild the score as an exact rational using independent histogram and cross-cell comparisons. Passing would qualify only the synthetic discriminator for these two distinct-shift laws and the Euler law.

Import correction at 2026-12-05T05:46:52Z. The first G launch loaded an unrelated W276 module with the same basename as the local B driver and stopped before calibration. Load the local B driver first. The numerical rule and all draw settings are unchanged.

## What was run

The primary generator drew 24 complete plant–Euler pairs in 56 proposals, at most eight for one packet. Each framed packet has 1,027 glyphs. The fixed mask left 403 training cells and 408 scored cells. `protocol.py` generated and separated the data. `predictor.py` and `weights.cpp` made the selections and sealed the untouched-half scores. `replay.py` and `replay_weights.cpp` rebuilt the source draws, wires, fold weights, certificates and scores independently. Primary generation took 1.72 seconds, selection 119.45 wall seconds and 108.35 aggregate CPU seconds, and the completed replay took 127.54 wall seconds before the additional tiny run. The largest selection used 8.45 CPU seconds. [Pre-run freeze](../../results/work/W376/primary_freeze.json) · [Generation](../../results/work/W376/primary_generation.json) · [Selection seal](../../results/work/W376/primary_selection_seal.json) · [Score seal](../../results/work/W376/primary_score_seal.json)

The two edge builders agreed on all 6,893,568 primary edge weights. The replay checked 56,631 certificate nodes and independently rebuilt selected-mask histograms and both holdout scores, agreeing to 2.3×10⁻¹³ total nats or better. The tiny exhaustive checker covered 768 masks and 31,488 matching objectives across 4-, 6- and 8-phase cases, including all 256 masks tied. Every full wire re-encrypted on its supplied chart. All Euler invariants held, with median 756.5 and 758 glyph changes per English and Finnish packet. [Primary audit](../../results/work/W376/primary_audit.json)

The follow-up drivers in `scripts/work/W376/` are `ablate.py` (A), `distinct.py` (B), `exposure.py` (C), `calibrate.py` (D), `transfer.py` (E), `shape.py` (F) and `congruence.py` (G). The compiled code uses the existing Apple clang 21.0.0, C++17 and `-O3`. All analysis used the existing Python 3.9.6 standard library. The receipts preserve the per-stage times and SHA-256 commitments. W376 reads the normalized sources only for planting, independent replay and the explicitly supplied frequency projection in F.

| Follow-up | Complete selection tickets or menus | Selection wall seconds | Replay wall seconds |
|---|---:|---:|---:|
| A | 48 tickets, 3 component choices each | 348.14 | 53.26 |
| B | 72 tickets | 151.12 | 253.38 |
| C | 192 ticket and exposure combinations | 689.57 | 313.99 |
| D | 48 tickets, 35 smoothing rules each | 19.85 | 16.83 |
| E | 64 tickets, 4 registration widths each | 141.39 | 131.64 |
| F | 72 tickets, 35 smoothing rules and 39 random matchings each | 10.30 | 14.63 |
| G | 96 fresh tickets | 270.82 | 247.08 |

Use `python3 -B scripts/work/W376/reproduce.py launch check_w376 primary ablation distinct exposure calibration transfer shape congruence` to recreate the packets, matching certificates, scores and audits under a new task-local generated directory. Individual suite names can be supplied for a smaller rebuild. The launcher recompiles both edge builders and compares exact bytes or canonical scientific content with timing fields and their dependent seal hashes omitted.

The two clean rebuilds covered the primary and follow-ups A, B, D, E, F and G. Twenty-four artifacts matched byte for byte and 32 matched in scientific content. The exposure sweep in C passed the separate edge, certificate, source and score replay on its original packets. Five in-memory verifier checks rejected a duplicate matching vertex, an infeasible assignment dual, a changed scored glyph, a changed external frame glyph and a twin with a corrupted terminal bigram. The 50 compact receipts total 498,659 bytes, with a largest file of 84,280 bytes. The local generated directory ignores the bulk packets, archives and binaries. [Independent rebuild receipt](../../results/work/W376/reproduction_audit.json) · [Artifact manifest](../../results/work/W376/artifact_manifest.json) · [Audit corrections](../../results/work/W376/freeze_amendments.json)

## Results

### Frozen primary comparison

| Edition | At least 12 true pairs | All 17 pairs | Exact starts | Correct starts out of 96 | Selected plant gain | Supplied plant gain | Selected Euler gain | Supplied Euler gain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| English | 6/12 | 2/12 | 10/12 | 87 | +0.146091 | +0.214307 | −0.024626 | −0.010200 |
| Finnish | 10/12 | 4/12 | 10/12 | 88 | +0.196367 | +0.235650 | −0.022417 | −0.012394 |

Gains are mean nats per held-out glyph against separate histograms at the corresponding starts. Both editions passed the gain and Euler thresholds. English fell two plants short of the pair threshold, so the primary bilingual benchmark did not qualify. The two English and four Finnish exact matchings also had exact starts. The joint estimator recovered 0/12 complete masks on either Euler cohort. The selected outputs are masks, phase pairs and glyph probabilities. The study generates no candidate plaintext to read. [Primary audit](../../results/work/W376/primary_audit.json)

### A — Supplied-component ablations and reference-panel symmetry

| Plant comparison | English pooled log probability | Finnish pooled log probability | English ≥12 true pairs | Finnish ≥12 true pairs |
|---|---:|---:|---:|---:|
| Forced common reset | −4.160292 | −4.108615 | 0/12 | 2/12 |
| Joint starts and pairing | −3.961576 | −3.886645 | 6/12 | 10/12 |
| Supplied starts | −3.918830 | −3.840409 | 6/12 | 11/12 |
| Supplied pairing | −3.865694 | −3.820872 | supplied | supplied |

Supplying the pairs recovered all eight starts on all 24 plants, so that row reached the fully supplied benchmark. Supplying starts left the English count at 6/12 and improved the Finnish count to 11/12. The reference-free symmetry produced identical symbolic scores on 48/48 tickets, because rotating both columns and exchanging the two starts permutes their names after E1 is removed. Counting up to that symmetry recovered no additional complete primary plant masks. With E1 included, the selected orientation beat its prescribed flip by +0.065494 and +0.077541 nats per glyph on average in English and Finnish. [Ablation audit](../../results/work/W376/ablation_audit.json)

### B — Exact ties versus two distinct-shift controls

| Edition and chart | Mean selected gain | Minimum selected gain | Mean with supplied starts and scaffold | At least 12 scaffold pairs | Exact starts |
|---|---:|---:|---:|---:|---:|
| English paired | +0.132975 | +0.039993 | +0.220108 | 6/12 | 6/12 |
| English neighboring shifts | +0.072602 | +0.041604 | +0.103319 | 0/12 | 0/12 |
| English unrelated distinct shifts | +0.060545 | +0.026765 | −0.052125 | 0/12 | 0/12 |
| Finnish paired | +0.180136 | +0.066800 | +0.244402 | 7/12 | 9/12 |
| Finnish neighboring shifts | +0.104147 | +0.057281 | +0.059977 | 0/12 | 0/12 |
| Finnish unrelated distinct shifts | +0.103805 | +0.066735 | −0.060592 | 0/12 | 0/12 |

All 48 distinct-shift packets gained more than +0.02 with inferred starts and pairs, even though no two phases shared a shift in any of them. The positive arm missed the B attribution requirement in both editions, so B has no qualified positive replication. The distinct-shift gains are direct witnesses that the predictive threshold does not specifically identify equality. All 24 triples were complete after 42 total proposals. The anchor sampler replay exhausted 2,169 cyclic subsets across 40 size and count settings. [Distinct-shift audit](../../results/work/W376/distinct_audit.json)

### C — Training exposure

| Edition and fitted suffix fraction | At least 12 true pairs | All 17 pairs | Exact starts | Plant gain | Supplied plant gain | Euler gain |
|---|---:|---:|---:|---:|---:|---:|
| English ¼ | 0/16 | 0/16 | 6/16 | +0.036228 | +0.137172 | −0.021846 |
| English ½ | 6/16 | 2/16 | 14/16 | +0.143890 | +0.201772 | −0.021307 |
| English ¾ | 14/16 | 8/16 | 14/16 | +0.211730 | +0.236922 | −0.029520 |
| Finnish ¼ | 1/16 | 0/16 | 3/16 | +0.041286 | +0.164960 | −0.014380 |
| Finnish ½ | 13/16 | 4/16 | 15/16 | +0.202733 | +0.245596 | −0.018259 |
| Finnish ¾ | 15/16 | 15/16 | 15/16 | +0.274189 | +0.284988 | −0.034147 |

The three doses fitted 199, 403 and 604 cells per packet and scored the same last 207. The three-quarter menu met the extension criteria in both editions. Moving from one-half to three-quarter exposure took eight English plants across the threshold with none crossing back, satisfying the fixed improvement rule. Seven of those eight retained the same start mask. In Finnish three crossed upward and one crossed downward. All 192 selections finished, using 659.08 aggregate CPU seconds. [Exposure audit](../../results/work/W376/exposure_audit.json)

### D — Trained smoothing and two-edge exchange costs

The adaptive predictor gained +0.155991 and +0.251446 nats per glyph over the tuned separate baseline on English and Finnish plants. It lost 0.113431 and 0.107545 on their Euler twins. Both tuned predictors saw the same original start selections. The top 12 exchange-cost links reached 66.67% precision in English and 81.25% in Finnish, against 58.82% and 76.47% for all links. The Finnish improvement of 4.78 percentage points missed the fixed five-point criterion. A uniform 12-edge subset has the same expected precision as all 17 links.

On true edges with a glyph seen only in the partner bin, the original add-one predictor gained 388.90 nats across 554 English held-out cells and 557.11 nats across 747 Finnish cells. Wrong edges also supplied positive partner-only evidence, 140.74 nats across 215 English cells and 95.43 across 149 Finnish cells. Normalization penalized cells whose glyphs appeared in neither column. This decomposition shows how prediction can improve even when a selected edge joins unequal shifts. [Smoothing and margin audit](../../results/work/W376/calibration_audit.json)

### E — Unseen-panel transfer

| Edition | At least 12 true pairs | Exact pairs | Correct held-out starts with 24 cells | Same-start plant gain | Same-start Euler gain |
|---|---:|---:|---:|---:|---:|
| English | 13/16 | 2/16 | 44/48 | +0.186029 | −0.016552 |
| Finnish | 15/16 | 6/16 | 46/48 | +0.231138 | −0.030094 |

This extension passed its frozen thresholds against Euler twins in both editions, using 533 fitting cells in six panels and scoring 140 cells in three new panels. Pooling's 24-cell registration got 22/23 true-zero and 22/25 shifted English starts, and 24/24 true-zero and 22/24 shifted Finnish starts. Separate registration alone scored 45/48 and 48/48 starts. Its absolute held-out log probabilities were −4.031975 and −3.984183 nats per glyph, compared with −3.843271 and −3.755771 after pooled registration and prediction. Width eight registered 43/48 and 46/48 starts with pooling. A zero-width choice yielded about half correct, as expected from the fixed zero start. [Transfer audit](../../results/work/W376/transfer_audit.json)

### F — Distinct-shift diagnostics

| Edition and chart | Gain after tuning both predictors | Projected original gain | Observed original gain | Fitted matching in lowest two divergence ranks |
|---|---:|---:|---:|---:|
| English paired | +0.141338 | +0.131856 | +0.132975 | 12/12 |
| English neighboring shifts | +0.051801 | +0.075728 | +0.072602 | 12/12 |
| English unrelated distinct shifts | +0.031540 | +0.069580 | +0.060545 | 12/12 |
| Finnish paired | +0.219986 | +0.170647 | +0.180136 | 12/12 |
| Finnish neighboring shifts | +0.130843 | +0.093443 | +0.104147 | 12/12 |
| Finnish unrelated distinct shifts | +0.120849 | +0.097420 | +0.103805 | 12/12 |

Both distinct-shift controls still surpassed the descriptive gain cutoff in each edition after separate predictors could tune smoothing. The selected pairing consistently joined phase bins with similar projected label marginals under all three chart laws. Its mean projected gain agreed with the observed mean within 0.011 nats per glyph in every arm. This supports an explanation based on similar marginal distributions, which can occur with unequal numerical shifts and with misaligned starts. The fitted and 39 complete random matchings set the 40-rank comparison per packet. [Shape and tuned-control audit](../../results/work/W376/shape_audit.json)

### G — Calibrated held-out discrepancy

| Edition and chart | Calibration calls | Calibration discrepancy range | Fresh calls | Fresh discrepancy range |
|---|---:|---|---:|---|
| English paired | 2/12 | −0.06107 to +0.03616 | 2/12 | −0.03303 to +0.05523 |
| English neighboring shifts | 2/12 | −0.08117 to +0.04401 | 1/12 | −0.05313 to +0.06433 |
| English unrelated distinct shifts | 1/12 | −0.04541 to +0.04241 | 1/12 | −0.05516 to +0.08542 |
| English Euler | — | — | 0/12 | −0.01238 to +0.01779 |
| Finnish paired | 1/12 | −0.03247 to +0.06143 | 1/12 | −0.11042 to +0.00808 |
| Finnish neighboring shifts | 1/12 | −0.04798 to +0.02919 | 2/12 | −0.11850 to +0.03496 |
| Finnish unrelated distinct shifts | 2/12 | −0.03257 to +0.06290 | 0/12 | −0.02338 to +0.07798 |
| Finnish Euler | — | — | 0/12 | −0.01111 to +0.01882 |

The strict cutoffs were −0.027102 in English and −0.024617 in Finnish. Every paired and distinct-shift packet passed the gain rule in both cohorts. Their rejections all came from the discrepancy rule. Every fresh Euler twin failed both rules. All 96 fresh selections completed, and the cross-cell replay reproduced every discrepancy exactly. The fresh paired calls fell well below 8/12 while the controls met their limits. The tested discrepancy failed as an equality screen with this exposure. Negative sample discrepancies are possible with a cross-product of two separately estimated differences. [Calibrated cutoffs](../../results/work/W376/congruence_cutoffs.json) · [Fresh discrepancy audit](../../results/work/W376/congruence_audit.json)

## Limits

The primary chart fixes the period, two antipodal starts, one hidden shared naming and 17 exactly paired shifts. The synthetic sources are two normalized editions of the same poem. The fresh packet cohorts use disjoint runo ranges, which can still share vocabulary and recurring phrases. Readable English or Finnish cannot be inferred from these glyph-frequency scores. The ordinary Euler controls preserve endpoints and directed bigrams and can erase phase-specific distributions. B and G use spaced anchors and joint source legality, so their paired plants have a different acceptance law from the primary plants. Their distinct-shift controls preserve natural text and a phase clock while giving concrete alternatives with no equal shifts. The source-frequency projection uses positional mixtures and ignores no-double and palette conditioning.

The primary run, each follow-up and the supplied-component benchmarks use their original frozen rules. Transfer used both a different split and more fitting glyphs than the primary run. Its controls were Euler twins, leaving the clock-preserving alternatives open in that transfer setting. The experiments leave the Eye Messages’ grouping, plaintext, numerical shifts and glyph naming unknown.

## Next

- Apply the six-panel transfer protocol to fresh clock-preserving distinct-shift controls. This would test whether B's prediction alias survives when both fitting and registration use different panels. About 60 minutes.
- Compare starts separated by 1, 16 and 17 on matched fresh synthetic charts. Measure registration and pairing separately to isolate the half-turn symmetry from other errors. About 75 minutes.

WORK_SUMMARY id=W376 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=57
