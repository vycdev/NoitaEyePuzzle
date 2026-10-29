# Matched-dose ratios — October 29, 2026

**No readable Eye text appeared. Packing, calibration and power gates pass; all ten main cells complete.** Global-motif reuse produces much higher closure ratios than pair-only reuse at the allowed passage doses. The saved-vector joint lookup keeps **2/10 cells**, both R1: cycle-three and full XGAK. This is a conditional finite-grid compatibility result, not identification of a cipher or source.

Owner/orchestrator Tier 1. UTC start **2026-10-29T01:18:16+00:00**; hard cap **10,800 measured awake seconds including closeout**. Checkpoints charge the larger of monotonic plus the initial charge and UTC elapsed on the owner-declared never-sleep Mac. Stage 5 finishes at **462.858 measured seconds**. Every stage is below its allotted time; final checks are in [CLOCK.jsonl](../results/matched_dose_ratios_20261029/CLOCK.jsonl).

| Stage | UTC start | UTC checkpoint | Measured seconds | Stage limit seconds |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-29T01:21:41.859814+00:00 | 2026-10-29T01:22:45.546900+00:00 | 63.687 | 1200 |
| 2 | 2026-10-29T01:23:01.794959+00:00 | 2026-10-29T01:23:36.163255+00:00 | 34.368 | 2700 |
| 3 | 2026-10-29T01:23:44.430147+00:00 | 2026-10-29T01:24:30.087051+00:00 | 45.657 | 2400 |
| 4 | 2026-10-29T01:24:35.463632+00:00 | 2026-10-29T01:25:16.453627+00:00 | 40.990 | 3000 |
| 5 | 2026-10-29T01:25:58.504286+00:00 | 2026-10-29T01:25:58.857622+00:00 | 0.353 | remaining total |

## Fixed inputs, packing and correctness

The unchanged step-63 source sampler uses nine hash-pinned public books, `book=trial mod 9`, the same normalization, exact opening tree and twelve-percent substitutions before inserting phrases. Lengths total 1,027 characters; 867 positions are unprotected. Draws are with replacement and paired across mechanisms; no unseen-book or independent-corpus claim. [Source pins](../results/matched_dose_ratios_20261029/SOURCE_AUDIT.json). The six requested mechanisms are retained. `nonabelian_letter_permutations` is full XGAK. U1_register1 and U2_3x5 are dropped because step 65 produced at most **1 and 0 passages**, respectively, at every tested dose; these implementations cannot reach eighteen as built.

R1 is exactly the step-65 same-book global motif, uniform length 24–40, independent body membership p, uniform legal position. R2′ (`R2p` in JSON) uses distinct same-book phrases of uniform length 24–32 on uniform pairs only. R3 proposes one uniform-length 24–40 motif with p=.3 membership plus k such pair phrases. Whole pair/mix plans are rejected on per-body overflow or duplicate phrase, before any encryption or detector access, with at most 4,096 attempts. Accepted plans are conditioned on physical fit; **R3 membership probabilities also change after conditioning**, so .3 is a proposal probability, not a measured retained fraction. Random per-body order and uniform stars-and-bars slack placement prevent overlap; every retained copy and protected prefix is checked. No overwritten-copy repair or detector-conditioned rejection is used.

| Structure | Dose | Fit / 200 | Fit rate | Attempts total | Largest attempts | Eligible |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | 0.5 | 200 | 100% | 200 | 1 | yes |
| R1 | 0.6 | 200 | 100% | 200 | 1 | yes |
| R1 | 0.75 | 200 | 100% | 200 | 1 | yes |
| R2p | 8 | 200 | 100% | 753 | 23 | yes |
| R2p | 9 | 200 | 100% | 1423 | 28 | yes |
| R2p | 10 | 200 | 100% | 4035 | 128 | yes |
| R2p | 12 | 200 | 100% | 85857 | 2659 | yes |
| R2p | 14 | 0 | 0% | 819200 | 4096 | no |
| R3 | 4 | 200 | 100% | 255 | 4 | yes |
| R3 | 6 | 200 | 100% | 488 | 10 | yes |
| R3 | 8 | 200 | 100% | 1634 | 42 | yes |

The exact fit rate means success within the bounded attempts, not first-proposal success. R2′ k14 has 819,200 failed proposals; this is not a proof of mathematical impossibility. Ten eligible doses freeze in [PACKING.json](../results/matched_dose_ratios_20261029/PACKING.json), which contains all 2,200 trial outcomes and the ladder digest. Stage 1 performs **zero encryption**. Ten additional deterministic plan replays pass. All **1,440 calibration packets / 1,478,880 characters** pass supplied-key encode/decode round trips; retained-copy totals are in [controls](../results/matched_dose_ratios_20261029/CALIBRATION_CONTROLS.json). The unchanged detector and early counter retain the step-65 32/32 exact regression evidence; seven historical code files are additionally checked unchanged against the starting commit. This known-source verification earns no unknown-key recovery credit.

## Calibration

Fresh trial ranges: packing **6,600,000–6,600,199**; calibration **6,700,000–6,700,023**; power **6,800,000–6,800,031**; main **6,900,000–6,900,127**; controls **7,000,000–7,000,031**. These are disjoint from all step-65 trial ranges. The extra deterministic replay uses 6,600,200. Source and key formulas are in [PLAN.json](../results/matched_dose_ratios_20261029/PLAN.json), written before packing. All R1 cells are rerun because the new task has a new planting module; no historical choice is regraded or reused.

All **1,440/1,440** plants are placed and measured. Eligible doses need 24/24 valid measurements; choose median passage count closest to eighteen, ties to lower dose, then require median in [12,26]. Five mechanisms calibrate under both R1 and R2′, satisfying every continuation gate. No R3 cell and no U4 cell calibrates. Thus only ten calibrated cells enter power and main. Calibration passage medians use the conventional midpoint; subsequent distribution tables use the predeclared inverse empirical CDF, including its lower median for even samples.

| Mechanism | R1 p: median | R2′ k: median | R3 k: median |
| --- | --- | --- | --- |
| pure_rotation | 0.6: 16 ✓ | 12: 12 ✓ | 8: 10 (outside) |
| cycle83_anchor_site | 0.6: 15.5 ✓ | 12: 13 ✓ | 8: 10.5 (outside) |
| cycle83_swap1_100 | 0.6: 17 ✓ | 12: 12 ✓ | 8: 8.5 (outside) |
| cycle83_cycle3_50 | 0.6: 14.5 ✓ | 12: 12.5 ✓ | 8: 9.5 (outside) |
| nonabelian_letter_permutations | 0.6: 18.5 ✓ | 12: 14 ✓ | 8: 9 (outside) |
| U4_packet36 | 0.75: 7.5 (outside) | 10: 3.5 (outside) | 4: 3 (outside) |

Full valid ladder, each entry 24/24:

| Mechanism | Structure | Dose → passage median |
| --- | --- | --- |
| pure_rotation | R1 | 0.5 → 9.5, 0.6 → 16, 0.75 → 22.5 |
| pure_rotation | R2p | 8 → 8, 9 → 10, 10 → 11, 12 → 12 |
| pure_rotation | R3 | 4 → 6, 6 → 8, 8 → 10 |
| cycle83_anchor_site | R1 | 0.5 → 8.5, 0.6 → 15.5, 0.75 → 24.5 |
| cycle83_anchor_site | R2p | 8 → 8, 9 → 9, 10 → 10.5, 12 → 13 |
| cycle83_anchor_site | R3 | 4 → 8, 6 → 9, 8 → 10.5 |
| cycle83_swap1_100 | R1 | 0.5 → 11, 0.6 → 17, 0.75 → 28 |
| cycle83_swap1_100 | R2p | 8 → 9, 9 → 10, 10 → 11, 12 → 12 |
| cycle83_swap1_100 | R3 | 4 → 7, 6 → 8, 8 → 8.5 |
| cycle83_cycle3_50 | R1 | 0.5 → 11, 0.6 → 14.5, 0.75 → 24 |
| cycle83_cycle3_50 | R2p | 8 → 9, 9 → 9, 10 → 10.5, 12 → 12.5 |
| cycle83_cycle3_50 | R3 | 4 → 8, 6 → 8.5, 8 → 9.5 |
| nonabelian_letter_permutations | R1 | 0.5 → 10, 0.6 → 18.5, 0.75 → 28.5 |
| nonabelian_letter_permutations | R2p | 8 → 10, 9 → 9, 10 → 10.5, 12 → 14 |
| nonabelian_letter_permutations | R3 | 4 → 7, 6 → 7.5, 8 → 9 |
| U4_packet36 | R1 | 0.5 → 5, 0.6 → 7, 0.75 → 7.5 |
| U4_packet36 | R2p | 8 → 2, 9 → 3, 10 → 3.5, 12 → 3.5 |
| U4_packet36 | R3 | 4 → 3, 6 → 2, 8 → 2 |

These are allowed matched-dose brackets, **not exact conditioning on eighteen passages**. R2′ main passage medians remain twelve; R1 medians range fifteen to twenty. Division by passages does not remove every effect of that remaining difference. [Calibration](../results/matched_dose_ratios_20261029/CALIBRATION.json), [dose freeze](../results/matched_dose_ratios_20261029/DOSE_FREEZE.json).

## Power pilot

**320/320 complete fingerprints, zero caps.** Each cell has sixteen fixed reference and sixteen held-out plants. For each ratio separately, a held-out plant is assigned to the structure with greater inclusive two-sided reference-rank depth; ties count as incorrect. The frozen gate needs at least 26/32 correct for one within-mechanism pair/ratio. This is an exploratory discrimination-power gate, not a significance test. Closure accuracy is **20/32 rotation, 25/32 anchor, 25/32 swap-one, 27/32 cycle-three and 28/32 full XGAK**; relation accuracy is **15/32, 22/32, 21/32, 21/32 and 21/32**, respectively. Two closure comparisons pass.

All five requested feature medians and interquartile ranges follow. Interval-valued off-share is shown as separate lower and upper endpoint summaries; undefined shares are not silently zero. Ratios are log1p here; raw ratios appear in the main table.

| Mechanism | Structure | log1p C/P | log1p R/P | Off-share interval | Extras/P | Max offsets |
| --- | --- | --- | --- | --- | --- | --- |
| pure_rotation | R1 | 2.38 [0.788, 3.88] | 1.13 [0.47, 1.73] | 0 [0, 0] to 0.545 [0, 1] | 1 [1, 1] | 1 [1, 1] |
| pure_rotation | R2p | 0.194 [0.105, 0.325] | 0.799 [0.547, 0.944] | 0 [0, 0] to 0 [0, 0.25] | 1 [1, 1] | 2 [1, 2] |
| cycle83_anchor_site | R1 | 2.08 [0.693, 3.31] | 2.46 [1.79, 2.81] | 0 [0, 0] to 0.263 [0, 1] | 1 [1, 1] | 1 [1, 1] |
| cycle83_anchor_site | R2p | 0.241 [0.167, 0.305] | 1.55 [1.32, 1.71] | 0 [0, 0] to 0 [0, 0] | 1 [1, 1] | 2 [1, 2] |
| cycle83_swap1_100 | R1 | 1.84 [0.619, 3.62] | 2.36 [1.63, 2.89] | 0 [0, 0] to 0 [0, 1] | 1 [1, 1] | 1 [1, 1] |
| cycle83_swap1_100 | R2p | 0.241 [0.105, 0.336] | 1.61 [1.24, 1.79] | 0 [0, 0] to 0 [0, 0] | 1 [1, 1] | 1 [1, 2] |
| cycle83_cycle3_50 | R1 | 2.12 [0.531, 3.05] | 2.11 [1.65, 2.71] | 0 [0, 0] to 0.0859 [0, 1] | 1 [1, 1] | 1 [1, 1] |
| cycle83_cycle3_50 | R2p | 0.182 [0.105, 0.31] | 1.51 [1.37, 1.68] | 0 [0, 0] to 0 [0, 0] | 1 [1, 1] | 2 [1, 2] |
| nonabelian_letter_permutations | R1 | 2.25 [0.981, 3.24] | 2.37 [1.92, 3.04] | 0 [0, 0] to 0 [0, 1] | 1 [1, 1] | 1 [1, 1] |
| nonabelian_letter_permutations | R2p | 0.208 [0.134, 0.236] | 1.65 [1.41, 1.82] | 0 [0, 0] to 0 [0, 0] | 1 [1, 1] | 2 [1, 2] |

ABOVE rates, in the same mechanism order: R1 **7,5,7,4,5 of32**; all R2′ **0/32**. Both ratios become +infinity on either threshold crossing, exactly as directed. A NumPy boolean initially prevented writing POWER.json; the measurements were already saved. Only JSON conversion was repaired, and the identical saved 320 measurements were summarized without regeneration, tuning or regrading. [Repair receipt](../results/matched_dose_ratios_20261029/REPAIR_LOG.json), [POWER.json](../results/matched_dose_ratios_20261029/POWER.json).

## Main cohort and bounded counts

**1,280/1,280 main fingerprints**, plus **64/64 dose-zero controls**, complete. Scope is cycles of length at most eight, unchanged detector, 120 seconds / two-billion-node packet cap. Early exit at the 1,381st closure or 2,381st relation is `ABOVE`, not a time/node cap. Both ratio coordinates are then +infinity; off-share has interval [0,1]. Every cell has **0% caps**, so none crosses the 25%-cap censoring rule. There are **179/1,280 ABOVE** packets, all R1; no cell or ABOVE observation is discarded. Right-censoring still prevents exact log-magnitude variance decomposition.

Entries are **median [first quartile, third quartile]**. Eye reference: **closures/passage = 69/18 = 3.833333**, **relations/passage = 119/18 = 6.611111**.

| Mechanism | Structure | Passages | Closures/P | Relations/P | ABOVE | Caps | Joint p | Lookup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pure_rotation | R1 | 15 [8, 21] | 10.9 [1.88, 43.4] | 2.44 [0.429, 5.6] | 30/128 (23.44%) | 0/128 | 0.007752 | incompatible |
| pure_rotation | R2p | 12 [10, 14] | 0.231 [0.143, 0.333] | 1.11 [0.75, 1.62] | 0/128 (0.00%) | 0/128 | 0.007752 | incompatible |
| cycle83_anchor_site | R1 | 20 [11, 30] | 13.2 [2.25, ∞] | 13.8 [7.27, ∞] | 39/128 (30.47%) | 0/128 | 0.015504 | incompatible |
| cycle83_anchor_site | R2p | 12 [11, 14] | 0.231 [0.1, 0.357] | 3.86 [3.18, 4.79] | 0/128 (0.00%) | 0/128 | 0.007752 | incompatible |
| cycle83_swap1_100 | R1 | 20 [13, 26] | 15.5 [3.36, ∞] | 14.2 [7.77, ∞] | 37/128 (28.91%) | 0/128 | 0.015504 | incompatible |
| cycle83_swap1_100 | R2p | 12 [10, 14] | 0.25 [0.111, 0.333] | 3.73 [3, 4.88] | 0/128 (0.00%) | 0/128 | 0.007752 | incompatible |
| cycle83_cycle3_50 | R1 | 17 [10, 26] | 10.8 [2.29, ∞] | 12.4 [5.33, ∞] | 36/128 (28.12%) | 0/128 | 0.054264 | compatible |
| cycle83_cycle3_50 | R2p | 12 [11, 14] | 0.25 [0.143, 0.375] | 3.7 [3, 4.67] | 0/128 (0.00%) | 0/128 | 0.007752 | incompatible |
| nonabelian_letter_permutations | R1 | 16 [9, 26] | 11.8 [2, ∞] | 13.1 [7.6, ∞] | 37/128 (28.91%) | 0/128 | 0.062016 | compatible |
| nonabelian_letter_permutations | R2p | 12 [11, 14] | 0.231 [0.154, 0.333] | 4.69 [3.7, 5.6] | 0/128 (0.00%) | 0/128 | 0.007752 | incompatible |

Dose-zero passage medians are **0 for rotation, 1 for anchor**, with **0/64 caps and 0/64 ABOVE**. They are descriptive controls, not recovery nulls or an added post hoc gate. [Main summary, every feature and control](../results/matched_dose_ratios_20261029/MAIN_SUMMARY.json).

## Frozen lookup, ranks and multiplicity

PROTOCOL.json is frozen at **2026-10-29T01:25:58.512345+00:00**, SHA-256 **`30d28428ccdc117e660f5ce5271b1879a62149223604752d8733bc792b5472d6`**, before the sole published-vector read at 2026-10-29T01:25:58.854260+00:00. It pins the inputs, code, dose, power and main receipts. The read is only the seven published scalar fields: **18 passages, 13 extras, maximum four offsets, 69 closures, 119 noncommuting relations, 17 agree / 59 fail off-overlap**, in the already published length-eight scope. No raw Eye ciphertext, maps, keys or plaintext are read or fitted. The vector was already given in the task; this is retrospective compatibility, not a fresh Eye holdout.

The first sixteen power plants per cell stay fixed references, leaving **all 128 fresh main plants for conformal calibration**. Feature depth is inclusive two-sided add-one rank support, conservative over intervals. The step-65 joint statistic is `T = -sum(log(q_j))`; its calibrated p is `(1 + count(main T >= Eye T))/129`. A cell is compatible at **p >= .05**. Five features are combined through this joint calibration. For the finite-grid union null, the multiplicity rule is **maximum cell p**, the intersection-union rule; keeping p>=.05 cells forms the model confidence set. It is not ten simultaneous independent exclusion claims.

This rule, recorded before packing, has minimum primary joint/union p **1/129 = .007752 <= .01**. The raw two-sided feature floor is **2/129 = .015504**, and the reported conservative **5×10 Bonferroni marginal floor is .775194**; no marginal one-percent claim is possible. If ten-way Bonferroni joint claims had been required instead of the predeclared union rule, their floor would be **10/129 = .077519**, which cannot reach .01. The grid's union p is **.062016**: it is not rejected at five percent. Source-book cycling and reused public books limit exact exchangeability/generalization; these simulated ranks are not probabilities that an actual cipher is correct.

Per-feature ranks follow. For exact features the rank entry is the number of main values at or below the Eye value, out of 128. For off-share, a range reports certainly-below through possibly-at-or-below counts because some controls are interval-valued. Full lower/upper ranks and marginal adjustments are in [EYE_LOOKUP.json](../results/matched_dose_ratios_20261029/EYE_LOOKUP.json).

| Mechanism | Structure | Counts at/below Eye, out of 128: C/P, R/P, share, extras/P, offsets | Two-sided feature p, same order |
| --- | --- | --- | --- |
| pure_rotation | R1 | 45, 98, 55–120, 5, 128 | 0.7132, 0.4806, 1.0000, 0.0930, 0.0155 |
| pure_rotation | R2p | 128, 128, 96–128, 0, 128 | 0.0155, 0.0155, 0.5116, 0.0155, 0.0155 |
| cycle83_anchor_site | R1 | 45, 29, 50–111, 1, 128 | 0.7132, 0.4651, 1.0000, 0.0310, 0.0155 |
| cycle83_anchor_site | R2p | 128, 126, 97–126, 0, 128 | 0.0155, 0.0465, 0.4961, 0.0155, 0.0155 |
| cycle83_swap1_100 | R1 | 37, 25, 62–117, 1, 128 | 0.5891, 0.4031, 1.0000, 0.0310, 0.0155 |
| cycle83_swap1_100 | R2p | 128, 127, 99–125, 0, 128 | 0.0155, 0.0310, 0.4651, 0.0155, 0.0155 |
| cycle83_cycle3_50 | R1 | 43, 42, 56–120, 6, 128 | 0.6822, 0.6667, 1.0000, 0.1085, 0.0155 |
| cycle83_cycle3_50 | R2p | 128, 124, 97–126, 0, 128 | 0.0155, 0.0775, 0.4961, 0.0155, 0.0155 |
| nonabelian_letter_permutations | R1 | 43, 30, 53–120, 7, 128 | 0.6822, 0.4806, 1.0000, 0.1240, 0.0155 |
| nonabelian_letter_permutations | R2p | 128, 110, 102–127, 0, 128 | 0.0155, 0.2946, 0.4186, 0.0155, 0.0155 |

Where the two Eye ratios sit in each cell:

- **pure_rotation R1**: 3.83 is above 45/128 simulated closure ratios; 6.61 is above 98/128 relation ratios. Closure maximum ∞; relation maximum ∞.
- **pure_rotation R2p**: 3.83 is above 128/128 simulated closure ratios; 6.61 is above 128/128 relation ratios. Closure maximum 0.765; relation maximum 3.33.
- **cycle83_anchor_site R1**: 3.83 is above 45/128 simulated closure ratios; 6.61 is above 29/128 relation ratios. Closure maximum ∞; relation maximum ∞.
- **cycle83_anchor_site R2p**: 3.83 is above 128/128 simulated closure ratios; 6.61 is above 126/128 relation ratios. Closure maximum 0.9; relation maximum 6.78.
- **cycle83_swap1_100 R1**: 3.83 is above 37/128 simulated closure ratios; 6.61 is above 25/128 relation ratios. Closure maximum ∞; relation maximum ∞.
- **cycle83_swap1_100 R2p**: 3.83 is above 128/128 simulated closure ratios; 6.61 is above 127/128 relation ratios. Closure maximum 0.714; relation maximum 7.62.
- **cycle83_cycle3_50 R1**: 3.83 is above 43/128 simulated closure ratios; 6.61 is above 42/128 relation ratios. Closure maximum ∞; relation maximum ∞.
- **cycle83_cycle3_50 R2p**: 3.83 is above 128/128 simulated closure ratios; 6.61 is above 124/128 relation ratios. Closure maximum 0.769; relation maximum 7.23.
- **nonabelian_letter_permutations R1**: 3.83 is above 43/128 simulated closure ratios; 6.61 is above 30/128 relation ratios. Closure maximum ∞; relation maximum ∞.
- **nonabelian_letter_permutations R2p**: 3.83 is above 128/128 simulated closure ratios; 6.61 is above 110/128 relation ratios. Closure maximum 2.3; relation maximum 8.5.

Every R2′ closure ratio lies below the Eye value; all R1 Eye closure ratios lie within their broad interquartile ranges. Eye relations exceed the rotation-R2′ maximum, lie in the upper tails of the other R2′ cells, and lie below the four non-rotation R1 medians. The maximum-four-offset statistic exceeds **all 128 samples in every cell**. The two compatible joint cells therefore do **not** reproduce every individual statistic: their joint calibration retains them at .054264 and .062016. There are **2/10 compatible cells**, removing **log2(10/2) = 2.321928 grid bits**, not key entropy or a recovered mechanical law. U4/R3 were screened out by calibration, not rejected by this Eye lookup.

## Structure versus mechanism

All five mechanisms are represented under both R1 and R2′ with 128 observations each. Exact variance of log1p ratios is **unavailable**, because ABOVE creates right-censored magnitudes. The predeclared ordinal sensitivity keeps every observation and ties all +infinity values. For closure ranks, **structure explains 47.045%** of total sum-of-squares, mechanism **0.201%**, interaction **0.114%**, within-cell variation **52.640%**. Structure clearly dominates mechanism on closures. For relation ranks the split is **21.023% structure, 20.041% mechanism, .646% interaction, 58.290% within-cell**: structure is slightly larger, but the two effects are comparable. These are ordinal effects, not a measurement of uncensored log-magnitude variance. No balanced R3 analysis exists because no R3 cell calibrated.

## Delivery, preservation and reproduction

An independent scalar audit verifies all sixty ladder cells, eighteen dose choices, 1,664 full fingerprints, ten held-out comparisons and all ten saved Eye scores without another published-vector read. It also checks the protocol/receipt pins and preserved historical code. [VALIDATION.json](../results/matched_dose_ratios_20261029/VALIDATION.json). All task writes, compiler temp files and bulk data are repository-local; native workers are single-threaded, at most two plus a waiting controller, and every owned helper exits. Python uses the venv absolute path because the shell lacks a `python` alias. No package installation, download, external research post, private fixture/scratch search, historical-answer access, game/save/login access, contact, other-process intervention, system/power setting or event-log access occurs. The owner 98%-plus-proven-equivalence recovery gate and AGENTS remain unchanged; zero recovery credit, cipher SIGNAL or Tier 2 promotion.

Owned paths: the three new matched-dose scripts and verifier, this note, this named result directory, IDEAS, README, and the existing fingerprint research-map node/derived HTML. Pending idea rows are folded if present; the daily summary has five full plain-English sentences. [Generated size/hash manifest](../results/matched_dose_ratios_20261029/GENERATED_MANIFEST.json), [reproduction](../results/matched_dose_ratios_20261029/REPRODUCE.md), [delivery checks](../results/matched_dose_ratios_20261029/CHECKS.json). Git history and the final response record the publication commit.

NEXT: Test a packing-feasible ladder of motifs shared by three to five bodies, with fresh synthetic calibration and four-offset power controls.
