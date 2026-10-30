# Independent structured-key pilot lag recount — step 421

The 112 saved synthetic packets (seven arms and their own nulls, eight groups per arm) independently reproduce every available lag field in the step 406 producer products. Both reducers agree exactly. Maximum absolute differences in counts, opportunities, S2, E8, bin counts, and the checked aggregate medians and totals are **zero**. This is measurement replication of a stopped pilot, not a new family test or rescue: **406 remains FAILED_CONTROL**. No readable plaintext was sought or appeared, no Eye input was accessed, and there is no recovery-gate credit.

The source packet file matched its manifest and closed-seal SHA-256, and all eight trial IDs and input hashes were frozen before numerical inspection. The three producer numerical products were hash-pinned and opened only after the independent measurement seal. The restricted export contains identity, language, arm-derived parent, and ciphertext S only; it contains no supplied keys or plaintexts. Same-trial unsuffixed arm is the null's parent by naming convention, rather than a source-supplied parent field. All 4,032 unordered body pairs have eligible observed prefixes. For each pair the observed ciphertext LCP has length d; the first differing tick is excluded, with equality and opportunity counted at d+1 through d+64. S2 sums lags 1–32, E8 divides lags 1–8 by S2, and E8 is undefined at zero. All 112 E8 values are defined.

The score file supplied 15,680 comparable scalar cells; the CSV supplied 784; PILOT.json supplied 182 aggregate cells. No discrepancies or pair/lag witnesses exist. The CSV does not supply per-lag counts or opportunities or bin opportunities; those are unavailable there, not agreements. Producer fingerprint, floor and triangle fields were not independently verified. Pair-level results, all lag counts and opportunities, undefined handling and exact comparison details are in the ignored receipts and hash manifest. No alternative scorer was selected.

## Descriptive results

The median E8 is the median of each packet's early share; the pooled ratio is total early hits divided by total S2; the ratio of medians divides median early hits by median S2. These quantities differ. Each arm and null has eight valid E8 values and zero missing.

| Arm | Original median S2 / E8 | Null median S2 / E8 | Original pooled / ratio of medians | Null pooled / ratio of medians |
|---|---:|---:|---:|---:|
| K0 | 90.0 / 0.366667 | 37.5 / 0.310710 | 0.399457 / 0.377778 | 0.372414 / 0.266667 |
| AP10 | 452.5 / 0.228596 | 110.5 / 0.306351 | 0.226992 / 0.253039 | 0.297521 / 0.321267 |
| SA10 | 173.5 / 0.356429 | 52.5 / 0.472562 | 0.344214 / 0.337176 | 0.393204 / 0.466667 |
| PC9 | 454.5 / 0.227174 | 81.5 / 0.277111 | 0.231858 / 0.205721 | 0.271410 / 0.251534 |
| IR9 | 473.0 / 0.201884 | 101.5 / 0.218709 | 0.197051 / 0.205074 | 0.218750 / 0.187192 |
| OR10 | 454.5 / 0.183773 | 106.0 / 0.192696 | 0.184224 / 0.192519 | 0.232643 / 0.202830 |
| ER82 | 436.0 / 0.233616 | 94.0 / 0.333101 | 0.232467 / 0.250000 | 0.291451 / 0.313830 |

Paired original minus own null: mean difference [conditional 95% percentile interval], valid/missing.

| Arm | Early 1–8 | Late 9–32 | S2 | E8 |
|---|---:|---:|---:|---:|
| K0 | 23.250000 [16.000000, 31.875000] 8/0 | 32.500000 [25.621875, 38.500000] 8/0 | 55.750000 [45.121875, 66.125000] 8/0 | 0.037958 [-0.014913, 0.089087] 8/0 |
| AP10 | 78.875000 [68.996875, 90.625000] 8/0 | 301.500000 [235.431250, 369.750000] 8/0 | 380.375000 [303.743750, 461.378125] 8/0 | -0.057903 [-0.107383, 0.001684] 8/0 |
| SA10 | 37.750000 [31.621875, 44.000000] 8/0 | 79.250000 [66.875000, 89.875000] 8/0 | 117.000000 [106.000000, 129.250000] 8/0 | -0.033899 [-0.124484, 0.049439] 8/0 |
| PC9 | 70.500000 [59.625000, 82.375000] 8/0 | 249.750000 [217.996875, 274.500000] 8/0 | 320.250000 [285.493750, 347.250000] 8/0 | -0.021501 [-0.060187, 0.023835] 8/0 |
| IR9 | 70.875000 [62.743750, 81.003125] 8/0 | 299.375000 [265.500000, 328.875000] 8/0 | 370.250000 [329.875000, 406.759375] 8/0 | -0.012036 [-0.066466, 0.046145] 8/0 |
| OR10 | 69.250000 [55.371875, 84.125000] 8/0 | 333.625000 [294.125000, 374.125000] 8/0 | 402.875000 [355.500000, 451.253125] 8/0 | -0.035959 [-0.101896, 0.028104] 8/0 |
| ER82 | 75.875000 [64.621875, 87.750000] 8/0 | 275.000000 [224.750000, 322.509375] 8/0 | 350.875000 [292.490625, 405.762500] 8/0 | -0.047901 [-0.103036, 0.017827] 8/0 |

Pooled hits/opportunities by window: 1–4, 5–8, 9–16, 17–32, 33–64.

| Arm | Original | Own null |
|---|---|---|
| K0 | 164/1152, 130/1152, 232/2304, 210/4608, 134/9216 | 70/1152, 38/1152, 97/2304, 85/4608, 122/9216 |
| AP10 | 286/1152, 597/1152, 1286/2304, 1721/4608, 1724/9216 | 105/1152, 147/1152, 422/2304, 173/4608, 224/9216 |
| SA10 | 172/1152, 292/1152, 408/2304, 476/4608, 436/9216 | 57/1152, 105/1152, 151/2304, 99/4608, 173/9216 |
| PC9 | 254/1152, 516/1152, 1206/2304, 1345/4608, 1405/9216 | 104/1152, 102/1152, 404/2304, 149/4608, 197/9216 |
| IR9 | 204/1152, 531/1152, 1445/2304, 1550/4608, 1367/9216 | 48/1152, 120/1152, 486/2304, 114/4608, 178/9216 |
| OR10 | 220/1152, 525/1152, 1436/2304, 1863/4608, 1797/9216 | 74/1152, 117/1152, 477/2304, 153/4608, 190/9216 |
| ER82 | 272/1152, 560/1152, 1255/2304, 1492/4608, 1275/9216 | 96/1152, 129/1152, 397/2304, 150/4608, 218/9216 |

Intervals are percentile 95% intervals for the mean paired difference, conditional on these eight saved groups: 2,000 draws, seed 421200000, four whole groups resampled with replacement within each lowercase language stratum, identical indices across arms and their nulls, duplicate multiplicity retained. They are descriptive, not population inference or significance tests. Null mixing is uncertified, and matching does not make nulls independent. The data do not identify a source or key mechanism, establish solver performance, or add natural-family or rare-tail power.

## Instrument, checks and limitations

The nested pair/lag reducer and separately implemented Boolean/vector reducer agree on all 112 packets and 3,969 exhaustive short binary pairs. Tests cover 64 boundary lags, clipping, unequal lengths, identical/prefix-only/zero-prefix pairs, relabeling, zero denominators, even medians, record identity and linkage mutations, count/opportunity mutations, and missing versus undefined values. The supplied-state physical control is a binary rotor that emits state then XORs its input bit; a separate abstract exact-count fixture shifts a hit from lag 1 to lag 9. Each changes E8 from 1 to 0 with S2 fixed at 1 through the actual pre-pilot numerical prose and aggregation, with serialized rebuilds. This is instrument sensitivity, not physical-model or family power.

The 28-record pilot uses the smallest trial in each language and all arms and nulls. It passed both reducers; 0.343 seconds measured, with a conservative doubled full-recount and resampling forecast of 2.747 seconds plus 1,200 seconds reserve. Full measurement took 0.812 seconds. A clean reconstruction from the restricted export recomputed all pair and packet values and exact resampling selections, then byte-matched summary, numerical prose, comparison, status and tables; separate reconstruction took 0.979 seconds. Start 02:00:16 UTC on October 30, 2026; all stages and closeout were inside the three-hour cap. One worker and numerical threads set to one.

The generic comparator and status branches were tested before pilot, but the producer-schema adapter and the final extended Markdown table renderer were built after the measurement seal and pilot, respectively. The artificial shift controls exercised the pre-pilot numerical prose and aggregation, not that later table renderer. Thus the requested pre-pilot test of the *entire final report* was not achieved; the already exposed rows are not presented as fresh validation. The table and comparison are independently rebuilt byte-for-byte. No producer rules were changed. See [reproduction and limitations](../results/structured_key_pilot_lag_independent_recount_20261030/REPRODUCE.md), [input freeze](../results/structured_key_pilot_lag_independent_recount_20261030/INPUT_FREEZE.json), [measurement seal](../results/structured_key_pilot_lag_independent_recount_20261030/MEASUREMENT_SEAL.json), and [reconstruction receipt](../results/structured_key_pilot_lag_independent_recount_20261030/RECONSTRUCTION.json).
