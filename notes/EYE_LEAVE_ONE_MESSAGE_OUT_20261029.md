# Fixed leave-one-message-out Eye fingerprint — October 29, 2026

No readable plaintext appeared or was sought. The fixed deterministic ten-set census is complete, with an **input-read deviation** described below. The full baseline reconciles; every deletion drops all eight incident message pairs. Removing E1 or W1 destroys the 13-position run. Removing W1 produces the largest drop in S2, from 66/1,152 to 39/896. Removing E3 produces the largest absolute changes in b (110.904109589 to 125.658210948), primary bc (92.269005848 to 102.845410628), and C6 (32.509132420 to 47.786381842). These are descriptive changes, not localization or causation claims.

The detector rerun returns 18/17/14/13/18/15/18/11/11/9 passages for full and E1/W1/E2/W2/E3/W3/E4/W4/E5 removal respectively. Each is exactly the induced subset of the 18 original passages: no new subset passage and no surviving original passage lost on rerun. The primary bc mask retains the original full-set endpoint mask on all surviving bodies, including an endpoint whose partner was removed. The subset detector mask differs for E1, W1, E2, E4, W4 and E5; the two bc values and denominators are shown below. Prefix cuts, complete masks, passage endpoints, offsets and explicit bijection witnesses are exported in [MASKS.json](../results/eye_leave_one_message_out_20261029/MASKS.json) and [PASSAGES.json](../results/eye_leave_one_message_out_20261029/PASSAGES.json). Original passage P01–P18 is destroyed in the induced catalogue exactly when either named endpoint is removed; the table lists each pair.

The baseline full-set flatness all/b/bc is **155.4469328140214 / 110.9041095890411 / 92.26900584795321**; T_b/T_bc are **7116.508650519031 / 6863.093117408906**, EW_b is **0.08782557042401293**. C6 is **32.509132420091326**, within 3.6×10⁻¹⁴ of the historical floating result 32.50913242009129. Lag counts are **4/11/17/34/17**, opportunities **144/144/288/576/1152**, S2 **66/1152**, E8 **15/66**, and Lmax/N4/N8/RF **13/2/1/26-of-83**. The exact step155 marginals also reconcile. All 18 full detector witnesses independently pass bijection, maximality and filter verification; an independently implemented brute-force detector agrees with the catalogue on all ten sets. The six structure baselines are 18 passages, 13 extras, 4 maximum offsets, at least 69 closures, 119 noncommuting comparisons and 25 triangle agreements without failures.

The exact original fixed opening cuts are 24/24/24/5/9/5/20/20/20; the full detector's earlier-body prefix cuts are 0/24/24/2/5/5/9/20/20. These are different historical conventions, and neither was shifted to reach a reference. Character and transition denominators are distinct. The historical “without E1/W1” removed that pair alone; here a message removal eliminates all incident pairs. Lag counts are all occupancies after the first mismatch, not first-return hazards. Tables are rounded for display; unrounded values, all changes and absolute-change rankings (ties ordered by the frozen message order) are in [TABLES.json](../results/eye_leave_one_message_out_20261029/TABLES.json) and [RANKINGS.json](../results/eye_leave_one_message_out_20261029/RANKINGS.json).

## Pilot, correction and validation

Start 19:28:56 UTC; completed ten-set validation before 19:38 UTC, within the three-hour cap. One worker and numerical pools one. Definitions and ten selectors were fixed before target computation in [DEFINITIONS.md](../results/eye_leave_one_message_out_20261029/DEFINITIONS.md) and [SELECTORS.json](../results/eye_leave_one_message_out_20261029/SELECTORS.json); all code and pilot pins are in [FROZEN.json](../results/eye_leave_one_message_out_20261029/FROZEN.json), [CONTINUATION_FREEZE.json](../results/eye_leave_one_message_out_20261029/CONTINUATION_FREEZE.json) and [FIXED_MASK_FREEZE.json](../results/eye_leave_one_message_out_20261029/FIXED_MASK_FREEZE.json). Fixture namespace 273000000. The final [pilot](../results/eye_leave_one_message_out_20261029/FIXED_MASK_PILOT.json) tested 3,969 exhaustive short-string pairs and binary runs through length eight, bins, clipping, missing/infinite denominators, a carried return run and removable isomorph, balanced flat fixture, and breaking controls. It exercised ten-set serialization and detected corrupt scalar, omitted message, duplicate passage and stale mask; the missing-file finalizer returns INCOMPLETE. Its two-times forecast was 105.48 seconds. These are deterministic instrument checks, not physical-family power or significance.

The original attempt stopped on a direct floating sum differing by 1.08048×10⁻⁹ from rational aggregation, just outside its 10⁻⁹ tolerance, before sealing deletion rows. The owner then directed continuation. The first replay replaced that independent calculation with exact rational aggregation and added the brute-force detector. Inspection of its sealed output exposed a separate implementation error: it had used only surviving passage endpoints for the primary mask, rather than the full-set endpoint mask restricted to surviving bodies. That intermediate output is superseded. A second replay corrected the mask, added a planted surviving-endpoint check, reran the pilot, pinned the corrected code and sealed all ten outputs before validation. Both errors and the earlier incomplete receipt remain preserved; neither selector, threshold nor scientific definition changed.

**Input-read deviation:** the published `data/derived/messages.json` was read once in each of the initial attempt and two replay executions, three reads in total, despite the original task's request for one read. The second replay was needed because the primary-mask mistake was discovered after the first replay had exited; full compliance with the original single-read rule is not claimed. All three readings had the same SHA-256 `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`. No other Eye input, private fixture, corpus, answer, game, other process or system settings were accessed. The `input_bytes` field in the baseline receipt means 1,027 body characters, not JSON file size.

A separate [fixture integrity audit](../results/eye_leave_one_message_out_20261029/FIXTURE_INTEGRITY.json) recomputed valid hashes on each corrupted export and still detected each semantic error. The [validation receipt](../results/eye_leave_one_message_out_20261029/FIXED_MASK_VALIDATION.json) covers all ten primary scalar and lag/run tables through independent histograms, exact or rational arithmetic, and a separate pair/run counter; every detector witness and catalogue membership was checked. The subset-mask bc and T_bc are re-aggregated from the subset histograms, although their final flatness helper is shared with the main implementation; this is a limit on their implementation independence. Exports were sealed and reopened for validation before aggregation. No new subset passage was found, so its audit is the independently verified empty set. The [ignored bulk manifest](../results/eye_leave_one_message_out_20261029/GENERATED_MANIFEST.json) pins the closed traces, and [CLOCK.jsonl](../results/eye_leave_one_message_out_20261029/CLOCK.jsonl) records checkpoints.

From the repository root, `python3 results/eye_leave_one_message_out_20261029/continuation_fixed_mask.py pilot` reproduces the synthetic pilot; `python3 results/eye_leave_one_message_out_20261029/summarize.py` regenerates the tables from the sealed ignored export without reading the input; the byte-identical replay is recorded in [REGENERATION.json](../results/eye_leave_one_message_out_20261029/REGENERATION.json). A new target replay requires a separately authorized one-read execution and a fresh task-local marker. No p-values, confidence intervals, fresh holdout, calibrated cutoff, family exclusion, GLOBAL/LOCALISED verdict, key fit or recovery-gate credit are claimed. Step102's localization pilot remains failed; steps155 and164 retain their historical scopes. No eight-message result was compared to unchanged nine-message synthetic distributions.

## Ten-set tables

### Scalar values

| Removed | all | b | bc fixed | bc subset | T_b | T_bc fixed | T_bc subset | EW_b | C6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full | 155.446933 | 110.90411 | 92.2690058 | 92.2690058 | 7116.50865 | 6863.09312 | 6863.09312 | 0.0878255704 | 32.5091324 |
| E1 | 138.027987 | 96.925187 | 84.8017241 | 86.5159915 | 6834.89169 | 6846.23043 | 6865.95575 | -0.00190753091 | 19.1645885 |
| W1 | 137.848649 | 96.6942356 | 93.3714286 | 98.6857143 | 6860.28861 | 6877.62869 | 6829.80392 | 0.0792963318 | 18.8220551 |
| E2 | 139.083516 | 103.499361 | 86.8208333 | 106.371429 | 7260.47097 | 6899.38793 | 7353.93236 | 0.0792317641 | 24.7816092 |
| W2 | 147.801296 | 110.441026 | 88.7625899 | 88.7625899 | 7162.45596 | 6816.38346 | 6816.38346 | 0.0795346135 | 31.6512821 |
| E3 | 160.799102 | 125.658211 | 102.845411 | 102.845411 | 7185.55601 | 6923.3073 | 6923.3073 | 0.163865369 | 47.7863818 |
| W3 | 152.964602 | 109.010554 | 100.688608 | 100.688608 | 7126.81067 | 6934.48541 | 6934.48541 | 0.125771493 | 30.701847 |
| E4 | 140.963696 | 100.861183 | 82.583691 | 85.2869198 | 7132.03117 | 6781.42762 | 6765.99781 | 0.0687823266 | 23.2904884 |
| W4 | 146.502203 | 107.371943 | 90.322449 | 88.7877629 | 7063.6528 | 6877.62869 | 6889.65878 | 0.0215942352 | 28.0592021 |
| E5 | 149.925602 | 112.403576 | 89.5983607 | 86.0261682 | 7102.39613 | 6768.50318 | 6759.09249 | 0.0548009828 | 33.0498084 |

### Retained sample sizes

| Removed | characters all/b/bc fixed | characters bc subset | transitions all/b/bc fixed | transitions bc subset |
| --- | --- | --- | --- | --- |
| full | 1027/876/513 | 513 | 1018/867/494 | 494 |
| E1 | 929/802/464 | 469 | 921/794/447 | 452 |
| W1 | 925/798/490 | 525 | 917/790/474 | 510 |
| E2 | 910/783/480 | 560 | 902/775/464 | 547 |
| W2 | 926/780/417 | 417 | 918/772/399 | 399 |
| E3 | 891/749/414 | 414 | 883/741/397 | 397 |
| W3 | 904/758/395 | 395 | 896/750/377 | 377 |
| E4 | 909/778/466 | 474 | 901/770/449 | 457 |
| W4 | 908/777/490 | 523 | 900/769/474 | 507 |
| E5 | 914/783/488 | 535 | 906/775/471 | 519 |

### Lag counts and opportunities

| Removed | five counts | five opportunities | S2 / opportunities 1–32 | E8 |
| --- | --- | --- | --- | --- |
| full | 4/11/17/34/17 | 144/144/288/576/1152 | 66/1152 | 0.227272727 |
| E1 | 3/7/12/19/14 | 112/112/224/448/896 | 41/896 | 0.243902439 |
| W1 | 3/7/12/17/14 | 112/112/224/448/896 | 39/896 | 0.256410256 |
| E2 | 4/10/17/28/12 | 112/112/224/448/896 | 59/896 | 0.237288136 |
| W2 | 4/7/11/33/15 | 112/112/224/448/896 | 55/896 | 0.2 |
| E3 | 4/10/13/32/14 | 112/112/224/448/896 | 59/896 | 0.237288136 |
| W3 | 4/9/17/29/14 | 112/112/224/448/896 | 59/896 | 0.220338983 |
| E4 | 2/8/12/24/13 | 112/112/224/448/896 | 46/896 | 0.217391304 |
| W4 | 2/11/14/29/11 | 112/112/224/448/896 | 56/896 | 0.232142857 |
| E5 | 2/8/11/27/12 | 112/112/224/448/896 | 48/896 | 0.208333333 |

### Marginals and runs

| Removed | F early | F late | weighted slope | early/flat | Lmax | N4 | N8 | RF numerator/denominator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full | 0.0606060606 | 0.515151515 | 0.0104731084 | 0.495888678 | 13 | 2 | 1 | 26/83 |
| E1 | 0.0731707317 | 0.463414634 | -0.00283650708 | 0.736842105 | 3 | 0 | 0 | 9/55 |
| W1 | 0.0769230769 | 0.435897436 | -0.00876601856 | 0.869281046 | 3 | 0 | 0 | 9/53 |
| E2 | 0.0677966102 | 0.474576271 | 0.00156206423 | 0.654545455 | 13 | 2 | 1 | 26/71 |
| W2 | 0.0727272727 | 0.6 | 0.021932058 | 0.399286988 | 13 | 2 | 1 | 26/70 |
| E3 | 0.0677966102 | 0.542372881 | 0.0123135054 | 0.487878788 | 13 | 2 | 1 | 26/73 |
| W3 | 0.0677966102 | 0.491525424 | 0.00516547556 | 0.608568443 | 13 | 2 | 1 | 26/73 |
| E4 | 0.0434782609 | 0.52173913 | 0.0155937271 | 0.353535354 | 13 | 2 | 1 | 17/59 |
| W4 | 0.0357142857 | 0.517857143 | 0.018560816 | 0.297999149 | 13 | 2 | 1 | 26/67 |
| E5 | 0.0416666667 | 0.5625 | 0.0230654142 | 0.285560923 | 13 | 2 | 1 | 17/60 |

### Detector readings

| Removed | induced | rerun | new | surviving originals absent | prefix cuts |
| --- | --- | --- | --- | --- | --- |
| full | 18 | 18 | — | — | 0/24/24/2/5/5/9/20/20 |
| E1 | 17 | 17 | — | — | 0/24/2/5/5/9/20/20 |
| W1 | 14 | 14 | — | — | 0/24/2/5/5/9/20/20 |
| E2 | 13 | 13 | — | — | 0/24/2/5/5/9/20/20 |
| W2 | 18 | 18 | — | — | 0/24/24/2/5/9/20/20 |
| E3 | 15 | 15 | — | — | 0/24/24/2/5/5/20/20 |
| W3 | 18 | 18 | — | — | 0/24/24/2/5/9/20/20 |
| E4 | 11 | 11 | — | — | 0/24/24/2/5/5/9/20 |
| W4 | 11 | 11 | — | — | 0/24/24/2/5/5/9/20 |
| E5 | 9 | 9 | — | — | 0/24/24/2/5/5/9/20 |

### Original passages and deletion effects

| Passage | bodies | start positions | length | offset | deleting either destroys induced passage | survives but absent on rerun |
| --- | --- | --- | --- | --- | --- | --- |
| P01 | E1/E2 | 52/64 | 25 | 12 | E1,E2 | — |
| P02 | W1/E2 | 61/36 | 25 | -25 | W1,E2 | — |
| P03 | W1/E2 | 28/33 | 28 | 5 | W1,E2 | — |
| P04 | W1/E2 | 59/69 | 27 | 10 | W1,E2 | — |
| P05 | W1/E2 | 31/71 | 25 | 40 | W1,E2 | — |
| P06 | E3/E4 | 62/71 | 28 | 9 | E3,E4 | — |
| P07 | E3/W4 | 62/74 | 28 | 12 | E3,W4 | — |
| P08 | E3/E5 | 62/72 | 28 | 10 | E3,E5 | — |
| P09 | E4/W4 | 67/70 | 34 | 3 | E4,W4 | — |
| P10 | E4/W4 | 81/84 | 26 | 3 | E4,W4 | — |
| P11 | E4/E5 | 56/57 | 33 | 1 | E4,E5 | — |
| P12 | E4/E5 | 67/68 | 30 | 1 | E4,E5 | — |
| P13 | E4/E5 | 70/71 | 28 | 1 | E4,E5 | — |
| P14 | E4/E5 | 71/72 | 28 | 1 | E4,E5 | — |
| P15 | W4/E5 | 67/65 | 33 | -2 | W4,E5 | — |
| P16 | W4/E5 | 73/71 | 28 | -2 | W4,E5 | — |
| P17 | W4/E5 | 74/72 | 28 | -2 | W4,E5 | — |
| P18 | W4/E5 | 33/32 | 33 | -1 | W4,E5 | — |

### New subset detector passages

| Passage | bodies | start positions | length | offset | found in cuts |
| --- | --- | --- | --- | --- | --- |

### Largest absolute changes

| Metric | removed | full | cut | change |
| --- | --- | --- | --- | --- |
| flatness | W1 | 155.446933 | 137.848649 | -17.5982842 |
| b | E3 | 110.90411 | 125.658211 | 14.7541014 |
| bc | E3 | 92.2690058 | 102.845411 | 10.5764048 |
| T_b | E1 | 7116.50865 | 6834.89169 | -281.616963 |
| T_bc | E5 | 6863.09312 | 6768.50318 | -94.5899327 |
| EW_b | E1 | 0.0878255704 | -0.00190753091 | -0.0897331013 |
| C6 | E3 | 32.5091324 | 47.7863818 | 15.2772494 |
| characters_all | E3 | 1027 | 891 | -136 |
| characters_b | E3 | 876 | 749 | -127 |
| characters_bc | W3 | 513 | 395 | -118 |
| transitions_all | E3 | 1018 | 883 | -135 |
| transitions_b | E3 | 867 | 741 | -126 |
| transitions_bc | W3 | 494 | 377 | -117 |
| doubles | E1 | 0 | 0 | 0 |
| S2 | W1 | 66 | 39 | -27 |
| E8 | W1 | 0.227272727 | 0.256410256 | 0.0291375291 |
| Lmax | E1 | 13 | 3 | -10 |
| N4 | E1 | 2 | 0 | -2 |
| N8 | E1 | 1 | 0 | -1 |
| RF | E1 | 0.313253012 | 0.163636364 | -0.149616648 |
| RF_numerator | E1 | 26 | 9 | -17 |
| RF_denominator | W1 | 83 | 53 | -30 |
| lag_count_1 | E4 | 4 | 2 | -2 |
| lag_count_2 | E1 | 11 | 7 | -4 |
| lag_count_3 | W2 | 17 | 11 | -6 |
| lag_count_4 | W1 | 34 | 17 | -17 |
| lag_count_5 | W4 | 17 | 11 | -6 |
| lag_opportunity_1 | E1 | 144 | 112 | -32 |
| lag_opportunity_2 | E1 | 144 | 112 | -32 |
| lag_opportunity_3 | E1 | 288 | 224 | -64 |
| lag_opportunity_4 | E1 | 576 | 448 | -128 |
| lag_opportunity_5 | E1 | 1152 | 896 | -256 |
| marginal_1 | W4 | 0.0606060606 | 0.0357142857 | -0.0248917749 |
| marginal_2 | W2 | 0.515151515 | 0.6 | 0.0848484848 |
| marginal_3 | W1 | 0.0104731084 | -0.00876601856 | -0.019239127 |
| marginal_4 | W1 | 0.495888678 | 0.869281046 | 0.373392368 |
| subset_bc | E2 | 92.2690058 | 106.371429 | 14.1024227 |
| subset_T_bc | E2 | 6863.09312 | 7353.93236 | 490.839241 |
