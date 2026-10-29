# Mixing dial confirmation — October 29, 2026

**No readable Eye text appeared. The provenance and sampler checks pass, and all four fresh flatness cohorts complete.**

Owner/orchestrator Tier 1. Start **2026-10-29T05:59:39+00:00**. Hard cap 10,800 measured awake seconds including closeout; report checkpoint **679.235 seconds**. Stage checkpoints and later delivery timing are in [CLOCK.jsonl](../results/mixing_dial_confirmation_20261029/CLOCK.jsonl). No unknown-key fitting, recovery-gate credit, new cipher SIGNAL, Tier 2 promotion or AGENTS.md addition.

The pre-plant [protocol](../results/mixing_dial_confirmation_20261029/PROTOCOL.json) SHA256 is `e02a02c4d693f2fae6d39a6bb2dad4e15796fe42e09ecd3de863f45ba76bf85e`. Finite-m key laws and the separate full-XGAK endpoint are unchanged from step 75. Full XGAK is a distinct historical prior, not a proved infinite-m limit. All source/key/feature choices, tail conventions, sample sizes and stop rules were frozen before new-source plants. Stage 0 uses old synthetic receipts only. No raw or cached Eye arrays were read.

## Stage 0: provenance audit

**PASS.** Fresh audit code imports no step-75 Python reporting code. It recomputes all 36 all/opening/repeat/combined-mask flatness median-and-bound summaries from saved per-plant label arrays. Every value matches its own cohort. All 1,024 old synthetic packets independently re-encrypt exactly under 1,024 distinct regenerated key hashes; trial IDs and m values agree. Per-cohort trial/key digests are in [AUDIT.json](../results/mixing_dial_confirmation_20261029/AUDIT.json), with full row provenance in ignored generated storage.

Pearson flatness is (83 Σcount² − N²)/N. At fixed N, 83/N is the algebraic lattice spacing; integer count-square sums also have fixed parity, so realized differences are multiples of 166/N. All listed coincidences have N=876. Distinct keys can produce equal count-square totals; equality of a scalar does not imply duplicated plants.

| Cohort | m | Mask / quantile | Value | Trial | Σcount² |
| --- | --- | --- | --- | --- | --- |
| stage1 | full | b/median | 80.773972603 | 28000004 | 10098 |
| sweep | 4 | b/median | 110.904109589 | 28300093 | 10416 |
| sweep | 16 | bc/lower | 61.824200913 | 28300187 | 9898 |
| sweep | 32 | b/median | 80.773972603 | 28300050 | 10098 |
| sweep | 32 | b/lower | 61.824200913 | 28300009 | 9898 |
| sweep | full | b/lower | 61.824200913 | 28300031 | 9898 |

No correction to the prior tables is needed. The closest-median choice remains **m*=8**, and the prior central-90% containing grid set remains **[2, 4, 8, 16]**. The 110.904 audit value agrees with the already-published Eye scalar; no target data were reopened to check it.

## Stage 1: total sampler

The old adapter discarded the already-drawn motif when no optional memberships were selected. The total sampler retains that motif and still inserts the same four forced copies at lags 30 and 35. Background, books, normalization, motif length/source, membership decisions, optional positions, forced positions and RNG formulas are preserved on successful old draws. [SAMPLER.diff](../results/mixing_dial_confirmation_20261029/SAMPLER.diff) records the code difference. A separately labelled forced-zero subpilot sets optional memberships to zero; it is not substituted into production.

Packing: **10,000/10,000** natural draws, including **4** natural zero-optional draws; **20/20** forced-zero draws. Every packet has four forced copies, and all nine books and both languages occur. The unbalanced packing-only language counts are EN 3,334 / FI 6,666, because contiguous trial IDs cycle three English and six Finnish books. Production cohorts are separately balanced. All **64** encrypted spot checks roundtrip with **zero adjacent doubles**. Successful-old-draw comparison: **1,000/1,000 identical plaintexts (100%)**, exceeding the frozen 99% threshold. [PACKING.json](../results/mixing_dial_confirmation_20261029/PACKING.json).

## Stage 2: four fresh confirmation cells

The fresh 29-million namespace is above all step-66–75 trial namespaces. Each cell has 400 distinct draws, exactly 200 EN and 200 FI, and all nine books. Cells and languages are interleaved with rotating cell order; no draws are replaced, rejected or selected. Each plant uses its own frozen-detector repeat-endpoint mask.

The primary Eye scalar is exactly the published 155.447. The inclusive two-sided add-one rank p is min(1,2(1+min(number≤Eye,number≥Eye))/(n+1)); Bonferroni multiplies it by four. The attainable corrected floor is **8/401 = 0.0199501**, below .05. Quantiles use inverse empirical CDF and the lower median.

| m | n (EN/FI) | Flatness median [90%] | ≤ / ≥ Eye | Raw p | Corrected p | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 400 (200/200) | 178.399 [131.686–243.054] | 90 / 310 | 0.453865337 | 1.000000000 | compatible |
| 8 | 400 (200/200) | 151.891 [117.463–201.513] | 226 / 174 | 0.872817955 | 1.000000000 | compatible |
| 16 | 400 (200/200) | 131.686 [100.652–171.126] | 347 / 53 | 0.269326683 | 1.000000000 | compatible |
| full | 400 (200/200) | 115.523 [89.015–151.244] | 387 / 13 | 0.069825436 | 0.279301746 | compatible |

**Full mixing is not rejected by the predeclared rule. Compatible tested cells: [4, 8, 16, 'full'].** These are predictive compatibility results conditional on the nine books, manufactured opening/copy law and key priors. They do not identify the actual cipher or exclude every strongly mixing mechanism.

Secondary quantities below are descriptive. b removes shared openings; bc also removes each plant’s own passage-detector endpoints. E/W correlation is Spearman correlation across 83 label counts, five east bodies versus four west bodies; clean uses bc.

| m | b median [90%] | bc median [90%] | Raw E/W median [90%] | Clean E/W median [90%] |
| --- | --- | --- | --- | --- |
| 4 | 107.304 [78.500–148.046] | 110.998 [77.793–156.323] | 0.416 [0.246–0.551] | 0.195 [-0.023–0.380] |
| 8 | 91.954 [70.162–122.653] | 93.550 [68.787–121.623] | 0.324 [0.168–0.474] | 0.084 [-0.097–0.284] |
| 16 | 83.427 [62.582–108.251] | 83.237 [62.806–111.247] | 0.272 [0.105–0.422] | 0.033 [-0.143–0.212] |
| full | 78.879 [60.498–103.324] | 78.858 [59.171–101.386] | 0.194 [0.012–0.362] | 0.002 [-0.194–0.181] |

Allowed published Eye comparison scalars: b=110.904109589, bc=92.269005848, raw E/W=0.275878364, clean E/W=-0.024676358. No significance claims use these secondary quantities.

Sensitivity changes optional membership only; all four forced copies remain. Each arm has 128 fresh draws, 64 per language, and uses an independent trial set. These are descriptive comparisons with no additional rejection claim.

| m | Optional membership | n | Flatness median [90%] | b median [90%] | bc median [90%] |
| --- | --- | --- | --- | --- | --- |
| 8 | 0.3 | 128 | 153.992 [112.775–199.412] | 89.680 [69.594–123.790] | 89.940 [68.691–130.348] |
| 8 | 0.9 | 128 | 152.053 [118.109–203.938] | 91.007 [69.783–120.758] | 89.118 [71.699–132.421] |
| full | 0.3 | 128 | 112.290 [87.075–143.971] | 79.826 [59.171–97.450] | 78.298 [58.601–96.330] |
| full | 0.9 | 128 | 116.169 [86.752–150.275] | 77.363 [59.929–101.808] | 76.020 [61.715–99.359] |

## Stage 3: second-order power pilot

Independent balanced pilot: 64 at m=2 and 64 full XGAK. All features use c1 after opening removal. Transition flatness counts ordered adjacent label pairs in 83×82 possible off-diagonal bins, never bridging bodies or removed positions. Return distances are to the preceding occurrence of that label within the same trimmed body; first occurrences are omitted. The tail is the 90th percentile, fixed before plants. E/W uses opening-removed label counts. A feature proceeds only at two-sided asymptotic Mann–Whitney p<.01, with tie and continuity correction. The gate is a synthetic power screen, not evidence about the Eye.

| Feature | m=2 median [90%] | Full median [90%] | MW p | Proceed |
| --- | --- | --- | --- | --- |
| transition | 8592.319 [7917.215–9989.630] | 6818.206 [6614.105–7022.308] | 1.68500108e-22 | True |
| gap_mean | 28.641 [25.931–31.620] | 28.651 [25.559–30.826] | 0.427504552 | False |
| gap_q90 | 60.000 [56.000–65.000] | 60.000 [55.000–64.000] | 0.309845254 | False |
| EW | 0.269 [0.049–0.467] | 0.025 [-0.163–0.224] | 9.19511689e-16 | True |

Passing features: **['transition', 'EW']**. Their distributions in the four confirmation cells are:

| m | Feature | Median [90%] | Eye rank |
| --- | --- | --- | --- |
| 4 | transition | 7571.812 [7053.708–8325.418] | unavailable |
| 4 | EW | 0.166 [-0.046–0.341] | unavailable |
| 8 | transition | 7053.708 [6802.506–7414.811] | unavailable |
| 8 | EW | 0.070 [-0.102–0.275] | unavailable |
| 16 | transition | 6849.607 [6661.205–7069.408] | unavailable |
| 16 | EW | 0.028 [-0.142–0.191] | unavailable |
| full | transition | 6802.506 [6614.105–7006.608] | unavailable |
| full | EW | -0.015 [-0.200–0.175] | unavailable |

**Eye ranks and the joint second-order m range are unavailable.** The prompt allows only already-published Eye scalars, while requesting new transition, previous-occurrence-distance and opening-only E/W scalars that are absent from frozen STAGE1.json. Its published raw and union-clean E/W values use different masks and cannot be substituted. No raw or cached target arrays were opened, and no ranks or joint range were invented. This input restriction was recorded in SCOPE.json and the pre-plant protocol, before any new-source plants. The synthetic pilot and passing-feature cohort summaries are complete; the requested Eye comparison is the blocked portion. Failed features have no reported full-cohort study. [SECOND_ORDER.json](../results/mixing_dial_confirmation_20261029/SECOND_ORDER.json).

## Independent checks, preservation and delivery

[VALIDATION.json](../results/mixing_dial_confirmation_20261029/VALIDATION.json): 16,192 independent direct expected-count, simple backwards-distance and scipy-Spearman comparisons; maximum error 1.82e-12. 2,304 new encrypted packets / 2,366,208 characters independently physically replay and roundtrip, with 2,304 distinct keys and zero adjacent doubles. Primary ranks/p-values, exact job order, language balance, nine-book coverage and trial-set disjointness pass. Historical sources, protocols, receipts and AGENTS.md match their frozen hashes. All original-file synthetic I/O inventories exclude Eye arrays/maps, scratch and historical answers.

All computation uses one single-threaded child at a time plus its controller, below six workers, and all helpers exit. Task writes, caches, temporary files and bulk outputs remain repository-local under ignored generated storage. No downloads, installs, private fixtures, broad scratch/results searches, game/save data, login, contact, external research post, unrelated-process intervention, system/power-setting changes or power/event logs. The owner 98%-plus-proven-equivalence recovery gate is unchanged and no gate run was attempted.

Compact receipts and code are tracked; bulk row packets and provenance have SHA256/size manifests. [REPRODUCE.md](../results/mixing_dial_confirmation_20261029/REPRODUCE.md) gives commands, dependencies and seeds. Pending idea rows are folded into IDEAS and deleted if present; the five-sentence daily summary and existing research-map node are updated. Map tests and staged artifact-budget checks are required before commit/push.


Charged stage durations include setup in Stage 0; gaps, validation and delivery also count toward the total cap.

| Stage | Measured seconds | Cap seconds |
| --- | --- | --- |
| Stage 0 | 243.605 | 1500 |
| Stage 1 | 12.394 | 1800 |
| Stage 2 | 175.944 | 4500 |
| Stage 3 | 18.751 | 2400 |

NEXT: Test whether the mixing-dial flatness verdict transfers to untouched natural-text windows from independent public books, using fresh balanced synthetic cohorts and the same frozen keys and scalar test.
