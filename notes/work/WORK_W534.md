# W534 — Distinguish panel and packet frequencies in homophone allocation (Codex worker, GPT-6, 2026-12-12T10:31:18Z–2026-12-12T11:25:38Z UTC)

## Result
The requested 60-feature classifier made 40 English and 22 Finnish false calls per 256 packet-wide simulations. The limit was 12.
Sharing frequencies slightly reduced within-packet spread in large samples. Covariance added little for classifying a single packet.
A separately calibrated follow-up averaged the five occupancy fractions and trained against three shared-frequency rivals.
It detected 82.3% of English and 92.3% of Finnish local allocations on fresh later-runo packets, with at most 3.93% false calls per rival.
TOOL applies to that synthetic screen. No Eye comparison, key fit or plaintext trial was made.

## Test as fixed before running

Synthetic only. I2289-6 proposed a distinct-count signature. Targeted searches of IDEAS and research-map for that ID, panel homophones, packet-wide allocation and occupancy profiles found no identical test. W510 used distinct and singleton counts. Its supplied-language stress test (Follow-up 5) called 271/1024 English packet cases scaled. Its unknown.py and frontier.py supplied the simulation and threshold conventions. Here the rival alone determines the threshold, the language is given and the multiplicity profile and its dependence are explicit.

- Use W510 parameters, unknown.design and screen.emit on K (NFC uppercase verse letters). One uniform runo per packet, resampled windows with shared prefixes imposed and all 36 W424 fork depths enforced. Lengths 98,102,117,101,136,123,118,119,113. Panel scaled uses ceil(count/3) capped at five for present letters, W510 trimming and double repair. Packet uses all nine projected words for shared proportions p and max(1,min(5,ceil(n p/3))) over the whole language alphabet, promoting repeated neighbors to at least two. Both sample excluding previous sign and permute panels separately fixing leading 66. Accept only union size 83. For EN/FI × scaled/packet × train XVII–XXX/test XXXI–L use first 512/256 accepted respectively within 10,000 attempts per cell. Python Random seed big-endian SHA256(W534|LANG-split-arm|proposal), zero-based.
- Per panel count signs used 1,2,3,4,≥5 times divided by length. Concatenate nine ordered rows, five sample variances and ten distinct sample covariances across rows (60). Per language pool both training arms for sample z-scores, drop constants, fit class means and sample covariances plus 0.1 I. Score log Gaussian scaled minus packet including determinants. Call scaled strictly above ascending training packet rank 487 of 512. Require ≥205 scaled and ≤12 packet calls out of 256 **in each language** for TOOL. Completed miss closes this rule only. Cap or failed audit UNKNOWN. No Eye comparison, key recovery or significance search.
- Compare a 50-column version omitting ten cross terms and 45 raw columns alone. Repeat all three after independently shuffling each panel position across packets within language, arm and split (seed arm string plus -mix, case panel index), recomputing moments and refitting. Also apply intact fits to mixed tests. Mixed rows preserve marginal profiles, no new union filter. Only intact 60 is primary. Report test frontier as W510 adapted to 205/12 (13th highest negative vs 205th highest positive), diagnostic only.
- Independently recount wires, verify moments, decisions and scores using Cholesky triangular solves against pivoted inversion, tolerance 1e-7 and identical calls. Recheck source and emission replay. No accuracy claim outside the two synthetic laws.

### Follow-up 1 — Separate calibration from fitting and source shift

Fixed after the primary miss. The retrospective intervals for 60 columns were nonempty. Keep **the original 512 fits**. Use 4,096 fresh accepted packet negatives on XVII–XXX for independent nearest-rank 95% calibration (3,892), then 2,048 new accepted per language and arm on each of XVII–XXX (same source block) and XXXI–L (transfer). Same generator and cap, tag LANG-independent-{cal,same,later}-ARM. Record runo index for each accepted case. Compare original in-fit and independent thresholds on both blocks. Require ≥1,639/2,048 true and ≤102/2,048 false in both languages on later runos for a successful calibration fix on 60. No retuning or primary regrade. Report same-block performance separately.

Compare 45, 15 moments alone, five means, two means (distinct and singleton fractions), and sum of nine separate five-dimensional panel Gaussian log ratios (no cross-panel terms), same independent cut and criteria. Six scores total, no significance claim. Use direct ordered-pair AUC via ranks, per-runo counts and verifier scores. Also test whether removing all between-panel association reduces accuracy, using fixed independent cut on one marginal-preserving panel remix of later packets per language/arm (same seed convention). No held-out threshold optimization for deployment. No real inputs.

### Follow-up 2 — Integrate sign choices on matched sources

Fixed before doing this calculation. Mixing preserves the marginals but destroys common runo and fork effects too. Measure how much **expected** cross-panel spread changes when sampling panel positions independently, for each arm separately. Use the same 256 fresh projected packets per language for both arms on XXXI–L, proposal seeds LANG-exact, cases 0–255. Integrate over sign draws and label permutations, with and without the full-union filter. Weight sources by acceptance for the filtered result. No threshold search.

For each panel carry the five bin counts and their 15 second products by number of distinct signs. At a letter, enumerate occupancy states by counts of pool signs in bins 0…5 (last capped) and previous sign's bin, resetting adjacency at run starts. Convolve letters, then use W510 inclusion-exclusion over missing non-head labels. Compute means, covariance of the five packet averages, expectation of the 15 within-packet sample covariance entries, and their counterparts after independent position-wise mixing. Attribute the mean gap to panel marginals. Compare coherent versus mixed expectation shifts with the full between-arm differences (report Euclidean/Frobenius norms, no direction selected after seeing values). Report profiles and covariance shifts separately. Check letter laws by exhaustive tiny assignments, panel distinct/singleton totals against W510, and filtered joint moments by a second finite calculation on a toy packet. Failure of any identity invalidates this diagnostic. Finite-source averages only.

### Follow-up 3 — Conservative five-mean screen and budget-matched rivals

Fixed after seeing Follow-up 1 English results. Use the same primary training packets (first 512 each) and independent calibration negatives (4,096) for five means with ridge .1. To leave slack for runo shift use the 97.5% packet rank 3,994, strict excess. Balance the fresh later draws by runo, first 100 accepted from each XXXI–L per language and arm, continuous zero-based proposal counter within LANG-balanced-ARM, cap 10,000 per such cell. A specific two-arm tool requires ≥1,600 scaled and ≤100 packet calls per 2,000 in **both** languages. Wider specificity requires ≤100 on each of two additional rivals as well. Report per-runo failures under 80/5, no per-runo tuning. This is a new validation conditional on the same books, no new runos.

Rivals are W510 matched (panel pre-repair size multiset assigned by packet frequency rank to present letters, then repairs) and apportioned (exact repaired local total, allocate among present letters with repeat floors through five to minimize sum of squared deviations from n p / 3 using shared packet p, alphabetical marginal cost ties). Check the discrete optimum by all one-seat transfers. Verify scores by triangular solves, reconstruct every decision on regenerated wires by separate source, budget and draw code. Keep the primary verdict distinct. No real data.

### Follow-up 4 — Can sharing be detected at population scale with marginal counts held fixed?

Fixed after the exact-moment and balanced tests. In the exact projected experiment the trace of expected within-packet covariance was smaller before mixing in both arms. Common runos, prefixes and coverage are alternative explanations. Test this direction on fresh sources **within each runo**, mixing proposals before reapplying coverage. The question is whether a small dependence can be detected across many packets, separate from identifying one packet.

- Eight cells EN/FI × scaled/packet × projected/natural. In each of runos XXXI–L draw 300 independent blocks of nine raw proposals per cell, 2,700 attempts per runo and cell, no callbacks for rejected packets. Seed tag LANG-association-SOURCE-ARM-RUNO, decimal runo number and proposal counter 0–2699. Projected keeps W510. Natural independently samples each complete window with replacement within that same runo, without prefix changes or divergence checks. Same budgets, repairs, naming and head in each. The natural scaled arm has independent panels given runo before acceptance, a negative control. Natural packet retains shared p as the only cross-panel link before acceptance.
- Within a block replace the panel in row i, column j by row (j−i) mod 9 at that column. This is an involution and every mixed packet uses nine distinct parents. Preserve exact panel marginals before coverage. Independently filter both arrangements on union size 83. For each arrangement sum (0.0025 − trace of sample covariance of the five panel fractions) over accepted rows, rejected rows contribute zero. Center fixed from Follow-up 2 to reduce noise from changing acceptance. Positive intact minus mixed predicts reduced spread. Report uncentered means, acceptance counts and no-filter comparison descriptively. Replay trace by pair distances and union by sign masks.
- Under independent panel columns conditional on runo, proposal blocks are invariant to the involution. Hence intact-minus-mixed block differences admit independent sign flips even with the coverage filter. Test each cell by 9,999 random sets of block flips, tag as above replacing runo by flips, replicate index 0–9998. Use rounded integer units of 10⁻¹² per row, upper inclusive plus-one tails and Holm .05 over eight. Require both natural packet rejections and neither natural scaled rejection to claim a detectable effect of sharing without projected forks. Require both projected packet rejections to claim persistence. A projected rejection alone could reflect the forks. No significance inference for differences between arms from comparing p-values. No reclassification of the primary or Eye evidence. Failure to detect is inconclusive for independence.

### Follow-up 5 — Can the same summaries distinguish all three shared-frequency rivals?

Fixed after the two-arm transfer and the matched-budget errors. A failure on rivals omitted from training might be a score-design issue. On fresh W510 projected packets, explicitly train for all three competitors. Use common-standardization Gaussian log density of scaled minus the maximum of packet, matched and apportioned densities. Use the same pooled sample scales and ridge .1. Primary here is the five means. Compare those means plus all 15 sample covariance entries to check for incremental utility in this harder task. One further diagnostic splits the last bin into 5,6,7,8,≥9 (nine means), testing whether censoring loses the difference. Three fixed scores, no picking a winner to change the earlier decision.

Each language separately, uniform runo per proposal, 2,048 accepted per training arm and 4,096 per negative calibration arm on XVII–XXX. Threshold = largest of the three independent 97.5th percentiles (rank 3,994). Test 4,096 fresh per arm on XXXI–L, require ≥3,277 scaled and ≤204 per rival for both languages for broader use. All draws LANG-composite-SPLIT-ARM with SPLIT fit, cal, test, zero-based proposal and 10,000 attempts per cell. Check the finite threshold interval against all rivals by direct order statistics and inverse count. Independently replay all proposed wires and the accepted scores from separate budgets, counts and raw-unit triangular solves. Report any successful diagnostic separately. This final comparison tests specificity within W534, with no cipher trial.

## What was run

Run from the repository root with `python3 -B scripts/work/W534/NAME.py`. Python 3.9.6 on PATH lacked NumPy. All calculations use the standard library and local W510 functions. No installs. Generation and independent JSON manifests include per-file SHA-256 and sizes for temporary wires under generated/work_W534. The wire filenames are the cell keys. Composite score files use composite-LANG-MODE.bin with byte counts and hashes in composite-LANG.json. The source and tree hashes are in generation.json. All listed seconds are elapsed per script, with at most two single-thread jobs in parallel.

| NAME in dependency order | Seconds | Work |
|---|---:|---|
| packets |26.66|3,539 proposals, 3,072 accepted|
| rebuild |20.66|Independent parse and wire replay, all proposals|
| profiles |16.63|12 fits, 18 evaluations, scores.json and primary.json|
| check |19.30|Independent recount, raw moments, Cholesky solve|

## Results

### Primary

The entries below count scaled calls on **scaled / packet** out of 256 each. I means intact, M means mixed. AUC is the fraction of all scaled-negative pairs correctly ranked, ties half. The final two columns give separate optimistic limits on intact tests. They are the most hits allowing 12 false calls and the fewest false calls requiring 205 hits.

|Language|Columns|I fit I test|I fit M test|M fit M test|I/I AUC|Max hits|Min false|
|---|---:|---:|---:|---:|---:|---:|---:|
|EN|60|237 / 40|235 / 50|235 / 48|.9563|211|12|
|EN|50|241 / 39|239 / 43|243 / 48|.9609|200|15|
|EN|45|243 / 39|238 / 40|246 / 41|.9669|220|10|
|FI|60|245 / 22|245 / 26|246 / 22|.9826|239|5|
|FI|50|249 / 25|248 / 22|250 / 21|.9850|241|4|
|FI|45|251 / 26|250 / 26|251 / 20|.9896|249|4|

The primary thresholds were −0.357710 EN and −0.713365 FI (see primary.json for full precision). Each fit called 25/512 training negatives. Every fit retained all columns. The 60-column test sets could meet both limits only at thresholds in [2.060,2.430) EN and [0.895,3.638) FI, rounded. Choosing those thresholds after inspection would turn the test into training. Raw profiles alone ranked better in both languages and mixing left substantial discrimination.

Proposals in train scaled, train packet, test scaled, test packet order were 575,574,285,284 EN and 603,606,313,299 FI. The 27,648 accepted panels needed 5,959 double promotions and no budget trims. All eight complete proposal digests and accepted byte streams matched separate construction using W510 replay.read_book, plan and audit.allocate. Recount used frequency maps and raw cross-products. The independent solver applied the equivalent diagonal penalty in unstandardized units, factored the covariance and solved lower-triangular systems. All 15,360 calibration and test scores agreed within 3.7 × 10⁻¹³ and every test call matched.

### Follow-up 1 results

`independent.py` took 212.78 s for 28,012 proposals and 24,576 accepted packets. `transfer.py` took 123.88 s, with maximum score discrepancy below 2.3 × 10⁻¹² and minimum test gap above 10⁻⁵. Each pair counts hits / false calls per 2,048. Same and later use independent calibration. Mixed uses the later test with panel columns shuffled separately.

|Language|Score|Same|Later|Mixed|Later AUC|Mixed AUC|
|---|---|---:|---:|---:|---:|---:|
|EN|60|1581 / 92|1598 / 104|1606 / 101|.9525|.9528|
|EN|45|1721 / 97|1732 / 105|1727 / 115|.9667|.9642|
|EN|15 moments|271 / 110|246 / 91|237 / 101|.6629|.6506|
|EN|Five means|1852 / 110|1871 / 149|1862 / 136|.9777|.9761|
|EN|Two means|1624 / 121|1630 / 136|1637 / 124|.9499|.9511|
|EN|Sum of panels|1830 / 99|1839 / 113|1837 / 124|.9776|.9760|
|FI|60|1912 / 97|1916 / 94|1915 / 97|.9869|.9848|
|FI|45|1967 / 92|1985 / 99|1968 / 101|.9927|.9913|
|FI|15 moments|279 / 109|279 / 91|280 / 91|.6582|.6608|
|FI|Five means|1992 / 96|2002 / 97|1998 / 100|.9951|.9951|
|FI|Two means|1889 / 103|1873 / 90|1869 / 101|.9841|.9847|
|FI|Sum of panels|1993 / 91|2002 / 100|2003 / 92|.9953|.9957|

Original 60-column thresholds gave 326/340 English and 197/195 Finnish false calls on same/later sources. Most of the excess is already present on fresh training-block windows. Raising those cuts to 2.394859 EN and .847472 FI via independent calibration substantially reduced false calls, but EN missed both requirements. No row passed in both languages. Five means and the sum of panel scores transferred well in rank even after mixing.

### Follow-up 2 results

`exact.py` took 194.13 s. At each distinct count d, a fixed set of j missing labels excluding the common head has avoidance probability C(83−d,j)/C(82,j). The independent naming permutations allow multiplication across panels before summing with coefficients (−1)^j C(82,j). For panel vector X and packet average M, expected sample covariance is (Σ E[XXᵀ] − 9 E[MMᵀ])/8. Under independent mixing the same panel marginals give Var(M) = Σ Var(X)/81. This gives a population comparison without noise from one random shuffle. Sign assignments are counted with integers, normalized moments evaluated in floating point.

|Language|Arm|Acceptance|1|2|3|4|≥5|
|---|---|---:|---:|---:|---:|---:|---:|
|EN|Scaled|.8973|8.056|11.473|10.557|5.203|3.056|
|EN|Packet|.9031|9.693|11.093|8.756|5.227|3.807|
|FI|Scaled|.8485|6.793|10.635|10.372|5.506|3.451|
|FI|Packet|.8647|8.998|10.297|8.337|5.169|4.408|

These are expected signs per 100 positions conditional on full coverage. Panel allocation produced fewer singletons and more signs used exactly three times. The five-mean gap had Euclidean norm .025752 EN and .031848 FI, versus .025737 and .031843 without conditioning.

Frobenius norms below are multiplied by 10⁶. Shift means the norm of the **difference of matrices** before and after mixing, computed on the scaled-minus-packet gap. The spread gap changes little. Dependence matters more for variance of the averages, so small changes in AUC do not establish independence.

|Language|Matrix|Intact gap|Mixed gap|Shift|Shift without coverage|
|---|---|---:|---:|---:|---:|
|EN|Expected sample covariance|181.21|186.59|10.13|10.12|
|FI|Expected sample covariance|204.68|205.75|10.93|11.40|
|EN|Covariance of averages|26.69|20.71|9.01|9.00|
|FI|Covariance of averages|27.95|23.04|9.72|10.14|

All 252 small pool/run cases matched exhaustive assignments. Of 13,824 enumerated three-panel toy outcomes, 8,256 achieved coverage. All 81 unnormalized components agreed within 3.7 × 10⁻¹⁴. Distinct-count masses and first two singleton moments matched W510 on all 9,216 full panels. A pre-run toy assertion initially compared equal numbers in lists versus tuples. I corrected that container mismatch before running the full cases.

### Follow-up 3 results

`balanced.py` took 143.10 s for 18,661 proposals and 16,000 accepted packets. `verify_balanced.py` took 146.66 s. Its `compare` argument verifies the complete wire digests and all 160 runo counts between balanced.json and validation.json. The second implementation used greedy allocation by greatest remaining deficit for the apportioned rival and raw-unit triangular scores from independent histograms. Score errors in the main run were below 4.7 × 10⁻¹³, minimum gap over .0009. An initial replay script filename shadowed W510's validate module. It was renamed before the replay.

|Language|Arm|Scaled calls / 2,000|Range per 100|Runos missing 80/5|
|---|---|---:|---:|---:|
|EN|Scaled|1678|71–93|4|
|EN|Packet|76|0–8|6|
|EN|Matched|109|0–12|11|
|EN|Apportioned|77|0–7|6|
|FI|Scaled|1885|90–97|0|
|FI|Packet|40|0–5|0|
|FI|Matched|152|3–14|14|
|FI|Apportioned|115|1–13|8|

The strict five-mean thresholds 1.2449117466296473 EN and 0.7541655319297664 FI passed the original two-arm contrast in aggregate. The exact local size multiset with packet ranking exceeded the false-call limit in both languages. Even just the local total with packet apportionment exceeded it in Finnish. This limits the tool to the specified two-arm simulations. The per-runo counts are diagnostics, each based on 100 draws.

For reuse on synthetic counts, `five_means.py` (11.64 s) exports the fitted raw-unit parameters to `results/work/W534/five_means.json`. Call `five_means.evaluate(model, language, rows)` with that parsed JSON, EN or FI and nine integer vectors of counts in bins 1,2,3,4,≥5. It returns the score and strict scaled call. The caller supplies legal full-coverage simulations. Counts alone cannot verify coverage. All 3,072 original packets produced the same labels as the paired fit, maximum score error below 3.2 × 10⁻¹³.

### Follow-up 4 results

Run `association.py EN` and `association.py FI` (1,543.91 and 1,455.37 s), then `association.py combine`. All 432,000 proposals completed. Each of the eight block files stores 6,000 rows in runo and block order with accepted count, centered sum after coverage and centered sum without coverage, first intact then remixed. Compute trace either by diagonal sample variances or by summing the 36 squared Euclidean panel distances and dividing by 72. Sign masks and direct unions agreed throughout. `check_flips.py` (89.19 s) recomputed all 79,992 random comparisons by summing just the entries assigned negative signs, matching all numerators and Holm adjustments.

|Source|Language|Arm|Accepted intact / mixed|Trace intact / mixed|Filtered Δ|Unfiltered Δ|p|Holm p|
|---|---|---|---:|---:|---:|---:|---:|---:|
|Natural|EN|Scaled|48296 / 48434|2532.01 / 2530.04|−1.69|−1.44|.8260|.8862|
|Natural|FI|Scaled|45964 / 45788|2459.57 / 2459.71|.25|−.51|.4431|.8862|
|Natural|EN|Packet|48528 / 48633|2523.71 / 2528.70|4.55|5.17|.0037|.0222|
|Natural|FI|Packet|46624 / 46643|2444.36 / 2449.41|4.34|5.75|.0058|.0290|
|Projected|EN|Scaled|48485 / 48517|2518.18 / 2521.09|2.62|4.68|.0677|.2031|
|Projected|FI|Scaled|45774 / 45998|2457.32 / 2461.94|3.75|2.14|.0183|.0732|
|Projected|EN|Packet|48778 / 48857|2519.39 / 2534.73|13.91|12.89|.0001|.0008|
|Projected|FI|Packet|46807 / 46744|2431.80 / 2441.33|8.33|10.02|.0001|.0008|

Trace and Δ are multiplied by 10⁶. Trace averages only accepted packets. Δ uses the centered intact-minus-mixed sum per proposal, giving zero contribution from each rejected arrangement. The natural packet effect is about five parts in a million of absolute variance, roughly 0.2% of the mixed trace. Both natural packet tests rejected independence. Neither natural local control rejected it. Both projected packet tests also rejected. The natural control isolates packet sharing in this simulator. A projected-only test would also respond to shared prefixes. These are eight within-arm comparisons with thousands of blocks, with no test of equality between arms and no single-packet power claim.

### Follow-up 5 results

The five means passed against all three rivals when all three were represented during training and calibration. The table counts strict scaled calls out of 4,096 per arm. The frontier columns protect all three rivals simultaneously and give separate retrospective operating points, as above.

|Language|Features|Cut|Scaled|Packet|Matched|Apportioned|Max hits|Min worst false|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|EN|Five means|1.120928|3370|161|138|85|3500|128|
|EN|Means + covariance|1.241827|3361|168|139|94|3471|152|
|EN|Nine means|1.459837|3451|171|138|103|3527|111|
|FI|Five means|.558998|3780|92|140|75|3882|33|
|FI|Means + covariance|.992834|3737|80|134|60|3841|38|
|FI|Nine means|.738820|3867|116|126|80|3956|19|

Five means gave 82.28% EN and 92.29% FI sensitivity with worst false-call rates 3.93% and 3.42%. The packet arm set all three English thresholds and matched set all Finnish thresholds. Adding covariance reduced detection at the calibrated operating points in both languages and lowered the best hit count attainable at the false-call limit on these samples. Splitting the upper tail raised detection. This comparison describes the fixed menu. No population ranking of the scores follows.

Run `composite.py EN` and `composite.py FI` (288.93 and 344.83 s), then the same commands with `replay` appended (282.01 and 290.04 s). All 41,574 EN and 44,569 FI proposals matched the independent wire digests, yielding 36,864 accepted per language. The six files of 28,672 scores each contain calibration followed by test, little-endian doubles, in table arm order excluding scaled for calibration. All score errors were below 1.6 × 10⁻¹² and all 98,304 test calls matched. No cell reached its proposal cap.

**Reusable synthetic screen.** Run `export_composite.py EN` and `export_composite.py FI` (176.45 and 144.19 s). Use the same `five_means.evaluate` interface with `results/work/W534/composite-EN-model.json` or `composite-FI-model.json`. These files contain the language-specific centers, regularized precision matrices, log determinants, arm order and cut. Each of the nine panel fractions contributes 1/9 to its bin average. The exported model reproduced all 32,768 held-out calls with score error below 5.4 × 10⁻¹⁴. The initial FI export stopped at the first key lookup because the file stem and seed tag use opposite language positions. I fixed the exporter to use the original seed tags, then checked regenerated training and test digests. No thresholds changed.

### Final verification

Run `verify.py` after regenerating the bulk files with packets, independent and both composite runs in that order. The check took 40.75 s. It reproduced the primary scores and controls, checked the exported parameters and verified 24 bulk hashes. Results contain 31 JSON files totaling 3,231,073 bytes, largest 419,485. The staged budget check inspected zero files because staging belongs to the job script. The direct size check covered every W534 result. Git listed the bulk files as untracked. I removed just those 24 verified temporary files (29,770,752 bytes) after verification. Both serialized screens work without the bulk outputs.

## Limits

- The primary test failed. The usable follow-up changes the features, training size, competitors and calibration rule. Its performance does not rescue the original threshold or isolate one cause of improvement.
- All follow-ups reuse the two K books and earlier choices of lengths and fork depths. Later runos are outside model fitting, but the same runos informed follow-up design through other random samples. Generalization to another book, unknown language, different rounding or partial sharing remains unknown. Empirical error limits are sample criteria.
- The two arms share an artificial prefix construction. Independent sign permutations preserve the pinned head and do not enforce ciphertext fork depths. Natural controls omit source projection. A between-panel association detected over many packets cannot identify the cause on one packet.
- No derived Eye file was opened, no fitted key was sought and no readability or recovery gate was run. No decryption outputs exist to read. The decision concerns generated packets only.

## Next

One useful external check would apply the frozen composite five-mean screen to a different full-length book per language, with the same window and rival laws, 4,096 accepted per arm (roughly 5–10 minutes of simulation on two cores plus source checks). This would require new source selection beyond W534. Within K, further cutoff searches on these same runos would reuse validation information.

WORK_SUMMARY id=W534 verdict=TOOL readable=no gate=none eye_data=no minutes=54
