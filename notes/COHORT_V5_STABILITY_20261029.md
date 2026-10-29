# Saved cohort v5 stability at 128 packets — step 231

Synthetic only; no Eye data were read or fitted, and no readable text was sought or produced. The primary estimates are empirical bootstrap frequencies conditional on six fixed saved packet populations. They are not probabilities for fresh books or keys, do not explain step 214 causally, and earn no cipher signal, card promotion, family exclusion, historical overwrite, or recovery-gate credit.

The full-cohort current-v3/v5 decisions reproduced step 172: 121 TB3, 121 TB6, 141 TB3 and 166 TB3 passed both; 148 Q4 failed both. O3 was not in step 172; its first retrospective full-cohort calculation failed both because S2 containment failed. In Q4 all six scalar containments, S2 and the late marginal failed. All individual step-172 containment flags also matched. The mathematical b and flatness ties versus published literal decimal references changed no complete v3/v5 decisions in any of the 73,728 resamples. Step 172's historical-v3 uses 15/66 for E8; this study's current-v3 uses .227, and both endpoint containments are retained in each record.

## Frozen design and evidence

The exact selected cohorts, stages, book/language counts, original files and expected/actual SHA-256 hashes are in [PRECHECK.json](../results/cohort_v5_stability_20261029/PRECHECK.json), [IDENTITY_CHECK.json](../results/cohort_v5_stability_20261029/IDENTITY_CHECK.json), and [ADDITIONAL_PINS.json](../results/cohort_v5_stability_20261029/ADDITIONAL_PINS.json). The exact allowlist comprises those listed files, the step 172 census detector input/output pinned by its generated manifest, step 172 frozen counters/detector and definitions, and O3's named confirm packet/score files and their producer manifest. No other cohort, control, stage, or generated cipher packet enters the results. O3 score rows lack a stage field; packet stage is confirm and the scores are joined on unique O3 trial identity and checked against packet language, book, source hash and key hash. O3 has 128 English and 128 Finnish packets; the five other identity and book counts are recorded in IDENTITY_CHECK. Source/key digests and ciphertexts for the five match the original pinned inputs and step172 inventory. O3's scores match its original packets on those available hashes. The supplied saved structure fields depend on the step172 detector for the five cohorts and the step124 scorer for O3; O3's first two English and two Finnish packets were checked against the step172 pinned detector.

The exact aggregation contract and executable commands are in [DEFINITIONS.md](../results/cohort_v5_stability_20261029/DEFINITIONS.md); code/inputs/pilot seals are in [FREEZE.json](../results/cohort_v5_stability_20261029/FREEZE.json). Ranks are inclusive ceil(.025 n_valid) and ceil(.975 n_valid); UNKNOWN closures do not count as hits; structure floors are ceil(.1 n); doubles veto the cohort. Current v3 uses all six scalar containments, S2, E8=.227 and the structure/double rules; v5 adds all four 155 marginal containments. Neither is a packet acceptance box. Counts and rational values were recomputed from all 1,408 ciphertexts using integer counts and exact fractions. Flatness and b references are 159644/1027 and 8096/73; S2 reference is 66. Other published rational reference values are exact decimal literals. Slope and Spearman use binary64 formulas/order/equality rather than a claim of exact arithmetic. The independent lag/marginal audit covers first two EN and FI packets in each cohort; O3 marginal comparisons were additionally recorded after the main run in O3_MARGINAL_AUDIT.json. Forward encryption and inverse physical decode matched the original ciphertext/plaintext for one EN and FI packet per producer; the forward audit is a task-local implementation of the pinned action semantics, not a claim of a second producer codec.

**Sequencing deviation:** the pilot and the initial main writer began before the forward half of the physical roundtrip audit was completed. The writer was stopped before its partial results were inspected, its partial output was preserved and hashed, the forward checks passed, and the same frozen deterministic run was restarted; no sampling settings changed. This does not satisfy the requested audit-before-any-resampling sequence. See [INTERRUPTION.json](../results/cohort_v5_stability_20261029/INTERRUPTION.json) and [FORWARD_AUDIT.json](../results/cohort_v5_stability_20261029/FORWARD_AUDIT.json). Additional pin verification and the explicit O3 marginal comparison were also recorded after the main calculation. The initial endpoint-audit failure was a verifier representation mismatch (integer 66 versus stringified rational 66), corrected before the frozen run; no numerical decision discrepancy remained.

Fixtures include all-pass, the six structure-floor boundaries, endpoint ties, .227 versus 15/66, mathematical versus literal b, missing/infinity, zero returns, double and UNKNOWN closure; duplicate/missing identities, corrupt and truncated exports were rejected. Thirty-two perturbed hand cohorts changed only early/flat containment and flipped v5 without changing v3; these are capability checks, not independent draws. Pilot 64 per mode/cohort took 58.99 seconds plus 10.58 seconds for its independent verifier, forecasting 74.2 minutes for the full computation and verification. Main writer: 3,417.22 seconds; independent verifier: 336.92 seconds. The finalizer accepted 73,728 unique complete records; the separate implementation reproduced every verdict and independently recounted endpoints for 576 predetermined replicates (32 per cell), with paired trial mapping and permutation checks passing. Main output and validation seals: [OUTPUT_SEAL.json](../results/cohort_v5_stability_20261029/OUTPUT_SEAL.json), [VALIDATION_SEAL.json](../results/cohort_v5_stability_20261029/VALIDATION_SEAL.json). The ignored bulk files are local and their hashes are recorded; rerunning requires the exact source-clone inputs.

The two 121 arms share 256 producer key hashes. No other cross-cohort producer source/key hash reuse was found in the available hashes, including O3; see [REUSE.json](../results/cohort_v5_stability_20261029/REUSE.json). Hash equality is not a proof of all possible dependence or independence. Stratified subsets of Q4 are necessarily the same entire 128-packet cohort in every replicate.

## Pass fractions

Counts are out of 4,096. MC standard errors are conditional simulation error, not uncertainty about the source population; paired v5-minus-v3 SE uses the replicate-level difference. Zero observed events do not imply zero population probability.

| Mode | Cohort | v3 | v5 | v5 − v3 | MC SE v3 / v5 / difference |
|---|---|---:|---:|---:|---:|
| stratified_bootstrap | 124 O3 | 0/4096 (0.0000) | 0/4096 (0.0000) | 0.0000 | 0.0000 / 0.0000 / 0.0000 |
| stratified_bootstrap | 148 Q4 | 0/4096 (0.0000) | 0/4096 (0.0000) | 0.0000 | 0.0000 / 0.0000 / 0.0000 |
| stratified_bootstrap | 166 TB3 | 3230/4096 (0.7886) | 1304/4096 (0.3184) | -0.4702 | 0.0064 / 0.0073 / 0.0078 |
| stratified_bootstrap | 141 TB3 | 3943/4096 (0.9626) | 2487/4096 (0.6072) | -0.3555 | 0.0030 / 0.0076 / 0.0075 |
| stratified_bootstrap | 121 TB3 | 3881/4096 (0.9475) | 1347/4096 (0.3289) | -0.6187 | 0.0035 / 0.0073 / 0.0076 |
| stratified_bootstrap | 121 TB6 | 1815/4096 (0.4431) | 683/4096 (0.1667) | -0.2764 | 0.0078 / 0.0058 / 0.0070 |
| stratified_subset | 124 O3 | 0/4096 (0.0000) | 0/4096 (0.0000) | 0.0000 | 0.0000 / 0.0000 / 0.0000 |
| stratified_subset | 148 Q4 | 0/4096 (0.0000) | 0/4096 (0.0000) | 0.0000 | 0.0000 / 0.0000 / 0.0000 |
| stratified_subset | 166 TB3 | 3661/4096 (0.8938) | 1823/4096 (0.4451) | -0.4487 | 0.0048 / 0.0078 / 0.0078 |
| stratified_subset | 141 TB3 | 4061/4096 (0.9915) | 2960/4096 (0.7227) | -0.2688 | 0.0014 / 0.0070 / 0.0069 |
| stratified_subset | 121 TB3 | 4045/4096 (0.9875) | 1698/4096 (0.4146) | -0.5730 | 0.0017 / 0.0077 / 0.0077 |
| stratified_subset | 121 TB6 | 1993/4096 (0.4866) | 949/4096 (0.2317) | -0.2549 | 0.0078 / 0.0066 / 0.0068 |
| unstratified_bootstrap | 124 O3 | 0/4096 (0.0000) | 0/4096 (0.0000) | 0.0000 | 0.0000 / 0.0000 / 0.0000 |
| unstratified_bootstrap | 148 Q4 | 0/4096 (0.0000) | 0/4096 (0.0000) | 0.0000 | 0.0000 / 0.0000 / 0.0000 |
| unstratified_bootstrap | 166 TB3 | 3237/4096 (0.7903) | 1297/4096 (0.3167) | -0.4736 | 0.0064 / 0.0073 / 0.0078 |
| unstratified_bootstrap | 141 TB3 | 3914/4096 (0.9556) | 2450/4096 (0.5981) | -0.3574 | 0.0032 / 0.0077 / 0.0075 |
| unstratified_bootstrap | 121 TB3 | 3862/4096 (0.9429) | 1326/4096 (0.3237) | -0.6191 | 0.0036 / 0.0073 / 0.0076 |
| unstratified_bootstrap | 121 TB6 | 1789/4096 (0.4368) | 711/4096 (0.1736) | -0.2632 | 0.0077 / 0.0059 / 0.0069 |

## Full component failures and distributions

Every entry is a replicate count out of 4,096; zero-valued components are shown. Failed-component counts include all 19 flags, including v5-only marginals. Onset distributions are counts of replicates at each number of onset packets, under the unchanged four-part rule.

### stratified_bootstrap — 124 O3

Component failures: flatness=557, b=0, bc=572, T_b=5, T_bc=0, EW_b=0, S2=4096, E8=0, F_early=0, F_late=0, slope=0, ratio=0, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 1:3071, 2:916, 3:109.

Onset-count distribution: 8:1, 9:4, 10:2, 11:15, 12:23, 13:53, 14:68, 15:92, 16:147, 17:204, 18:258, 19:344, 20:361, 21:386, 22:343, 23:367, 24:321, 25:278, 26:253, 27:181, 28:116, 29:98, 30:74, 31:43, 32:31, 33:11, 34:9, 35:6, 36:1, 37:1, 39:2, 41:1, 42:1, 44:1.

### stratified_bootstrap — 148 Q4

Component failures: flatness=4096, b=4096, bc=4096, T_b=4096, T_bc=4096, EW_b=4096, S2=4096, E8=0, F_early=0, F_late=2659, slope=0, ratio=0, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 7:1437, 8:2659.

Onset-count distribution: 0:4096.

### stratified_bootstrap — 166 TB3

Component failures: flatness=0, b=0, bc=1, T_b=0, T_bc=0, EW_b=0, S2=807, E8=68, F_early=1805, F_late=12, slope=599, ratio=1780, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:1304, 1:1163, 2:1087, 3:439, 4:97, 5:6.

Onset-count distribution: 0:28, 1:117, 2:328, 3:571, 4:725, 5:780, 6:626, 7:428, 8:265, 9:137, 10:60, 11:19, 12:8, 13:2, 14:2.

### stratified_bootstrap — 141 TB3

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=84, E8=70, F_early=133, F_late=420, slope=300, ratio=1361, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:2487, 1:1089, 2:322, 3:164, 4:27, 5:7.

Onset-count distribution: 0:18, 1:87, 2:233, 3:439, 4:616, 5:758, 6:690, 7:510, 8:359, 9:182, 10:122, 11:42, 12:21, 13:12, 14:5, 15:1, 16:1.

### stratified_bootstrap — 121 TB3

Component failures: flatness=0, b=0, bc=1, T_b=0, T_bc=0, EW_b=0, S2=211, E8=3, F_early=1747, F_late=84, slope=821, ratio=2156, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:1347, 1:1026, 2:1220, 3:456, 4:46, 5:1.

Onset-count distribution: 1:1, 2:15, 3:36, 4:88, 5:159, 6:328, 7:423, 8:486, 9:588, 10:526, 11:469, 12:324, 13:263, 14:177, 15:100, 16:59, 17:31, 18:13, 19:7, 20:3.

### stratified_bootstrap — 121 TB6

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=2160, E8=248, F_early=1088, F_late=85, slope=1795, ratio=1367, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:683, 1:1431, 2:1058, 3:559, 4:306, 5:59.

Onset-count distribution: 0:56, 1:205, 2:445, 3:676, 4:807, 5:691, 6:523, 7:327, 8:215, 9:94, 10:39, 11:11, 12:6, 13:1.

### stratified_subset — 124 O3

Component failures: flatness=279, b=0, bc=251, T_b=0, T_bc=0, EW_b=0, S2=4096, E8=0, F_early=0, F_late=0, slope=0, ratio=0, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 1:3597, 2:468, 3:31.

Onset-count distribution: 10:1, 12:2, 13:5, 14:10, 15:33, 16:65, 17:145, 18:211, 19:324, 20:441, 21:485, 22:543, 23:510, 24:484, 25:340, 26:220, 27:149, 28:67, 29:39, 30:17, 31:2, 32:2, 35:1.

### stratified_subset — 148 Q4

Component failures: flatness=4096, b=4096, bc=4096, T_b=4096, T_bc=4096, EW_b=4096, S2=4096, E8=0, F_early=0, F_late=4096, slope=0, ratio=0, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 8:4096.

Onset-count distribution: 0:4096.

### stratified_subset — 166 TB3

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=424, E8=11, F_early=1516, F_late=0, slope=248, ratio=1423, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:1823, 1:1172, 2:876, 3:202, 4:23.

Onset-count distribution: 0:3, 1:32, 2:154, 3:443, 4:874, 5:1049, 6:856, 7:481, 8:168, 9:34, 10:2.

### stratified_subset — 141 TB3

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=16, E8=19, F_early=16, F_late=185, slope=107, ratio=1049, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:2960, 1:953, 2:117, 3:60, 4:5, 5:1.

Onset-count distribution: 0:1, 1:14, 2:106, 3:338, 4:706, 5:895, 6:920, 7:686, 8:307, 9:97, 10:23, 11:3.

### stratified_subset — 121 TB3

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=51, E8=0, F_early=1464, F_late=13, slope=411, ratio=2015, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:1698, 1:1053, 2:1139, 3:201, 4:5.

Onset-count distribution: 2:1, 3:3, 4:29, 5:86, 6:199, 7:381, 8:592, 9:740, 10:740, 11:611, 12:406, 13:206, 14:76, 15:20, 16:5, 17:1.

### stratified_subset — 121 TB6

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=2055, E8=66, F_early=665, F_late=13, slope=1500, ratio=981, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:949, 1:1660, 2:963, 3:408, 4:110, 5:6.

Onset-count distribution: 0:11, 1:69, 2:287, 3:708, 4:961, 5:1035, 6:673, 7:287, 8:55, 9:10.

### unstratified_bootstrap — 124 O3

Component failures: flatness=599, b=0, bc=613, T_b=3, T_bc=0, EW_b=0, S2=4096, E8=0, F_early=0, F_late=0, slope=0, ratio=0, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 1:3024, 2:929, 3:143.

Onset-count distribution: 8:1, 9:1, 10:5, 11:5, 12:19, 13:35, 14:64, 15:84, 16:145, 17:194, 18:260, 19:330, 20:352, 21:366, 22:368, 23:379, 24:327, 25:286, 26:255, 27:197, 28:141, 29:91, 30:79, 31:43, 32:23, 33:19, 34:10, 35:7, 36:3, 37:3, 38:1, 39:2, 40:1.

### unstratified_bootstrap — 148 Q4

Component failures: flatness=4096, b=4096, bc=4096, T_b=4096, T_bc=4096, EW_b=4096, S2=4096, E8=0, F_early=0, F_late=2603, slope=0, ratio=0, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 7:1493, 8:2603.

Onset-count distribution: 0:4096.

### unstratified_bootstrap — 166 TB3

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=802, E8=74, F_early=1766, F_late=16, slope=614, ratio=1818, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:1297, 1:1158, 2:1094, 3:450, 4:91, 5:6.

Onset-count distribution: 0:20, 1:121, 2:341, 3:594, 4:758, 5:749, 6:559, 7:420, 8:266, 9:147, 10:73, 11:29, 12:12, 13:4, 14:2, 15:1.

### unstratified_bootstrap — 141 TB3

Component failures: flatness=0, b=0, bc=1, T_b=0, T_bc=0, EW_b=0, S2=107, E8=74, F_early=97, F_late=401, slope=293, ratio=1396, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:2450, 1:1163, 2:289, 3:154, 4:34, 5:6.

Onset-count distribution: 0:11, 1:90, 2:219, 3:467, 4:660, 5:713, 6:641, 7:530, 8:343, 9:214, 10:120, 11:53, 12:21, 13:9, 14:2, 15:2, 16:1.

### unstratified_bootstrap — 121 TB3

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=229, E8=5, F_early=1754, F_late=79, slope=807, ratio=2161, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:1326, 1:1050, 2:1221, 3:454, 4:44, 5:1.

Onset-count distribution: 2:9, 3:41, 4:71, 5:205, 6:282, 7:408, 8:565, 9:550, 10:538, 11:472, 12:340, 13:247, 14:165, 15:104, 16:43, 17:31, 18:13, 19:4, 20:7, 21:1.

### unstratified_bootstrap — 121 TB6

Component failures: flatness=0, b=0, bc=0, T_b=0, T_bc=0, EW_b=0, S2=2195, E8=236, F_early=1039, F_late=58, slope=1742, ratio=1330, passages=0, extras=0, max_offsets=0, closures=0, noncommuting=0, triangle_agreements=0, zero_doubles=0.

Failed-component-count distribution: 0:711, 1:1437, 2:1047, 3:578, 4:280, 5:43.

Onset-count distribution: 0:39, 1:185, 2:442, 3:698, 4:762, 5:736, 6:486, 7:357, 8:212, 9:95, 10:53, 11:22, 12:6, 13:2, 16:1.

Detailed machine-readable tables and literal-reference decision changes are in [TABLES.json](../results/cohort_v5_stability_20261029/TABLES.json). Repeat commands use the frozen scripts and the original exact input paths; main.jsonl contains per-replicate ordered indices, endpoints, valid denominators, structure counts and flags. No new Eye rank or target-placement test was performed.

O3's 256 selected trial IDs, book counts, language counts and available digest cardinalities are recorded in [O3_INVENTORY.json](../results/cohort_v5_stability_20261029/O3_INVENTORY.json). Across all 73,728 records, the mathematical versus literal b and flatness references changed zero individual containment flags as well as zero v3/v5 decisions; see [LITERAL_COMPONENTS.json](../results/cohort_v5_stability_20261029/LITERAL_COMPONENTS.json).

For the nonrational marginal, set x = (2.5, 6.5, 12.5, 24.5), wᵢ = Oᵢ and yᵢ = log((Cᵢ + 0.5)/Oᵢ); the slope is Σwᵢ(xᵢ − x̄)(yᵢ − ȳ) / Σwᵢ(xᵢ − x̄)², with weighted means. Python binary64 `math.log` and `math.fsum` supply the computation. Spearman is Pearson correlation of the 83 east and west histogram midpoint ranks, using the saved step-172 binary64 result. Equality and ties for these two are exact equality of the represented binary64 values; there is no epsilon-based equality or exact-real claim.
