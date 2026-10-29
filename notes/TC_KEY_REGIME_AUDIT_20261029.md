# Saved two-class key-regime audit, October 29, 2026

Synthetic-only, descriptive Tier 1 audit of step 113's 256 saved confirmation TC m16-L3 packets. **The common-shuffle split is 132 with zero crossings and 124 with at least one; corners are 9 and 7, triples 9 and 4.** E8 ≤ .227 occurs once, in the zero-crossing group, and the same case passes the separate 15/66 sensitivity. No readable text appeared; no Eye data were read or fitted. This is a partition of a fixed accepted-key/source prior, not an estimate of the Eye's regime or a causal test.

## Scope and checks

The exact two files match their original manifest sizes and SHA-256 values before the [task protocol](../results/tc_key_regime_audit_20261029/PROTOCOL.json) was frozen. The join is trial plus level, with m=16 established by the confirmation protocol and packet filter; all 256 keys are unique. Paired uniform controls are excluded from every table. For each raw permutation S, kS counts sites in F whose image is outside F; opposite-direction counts and the exact F/N origin sets recorded in `shuffleCross` agree. Zero kS describes **the common S only**, not the whole key or its per-letter actions U_a.

The binding [precheck](../results/tc_key_regime_audit_20261029/PRECHECK_PASS.json) passed before the first census: handcrafted 0/1/2 crossing permutations classified exactly, bad class and corrupted crossing list rejected, and a 128+128 fixture with 24 versus zero flags reconstructed both strata and pooled 24. On the first 16 saved TC rows, b and C6 and E8 agree within 1.14e-13; S2 and graph-independent mask counts agree exactly with the pinned scorer and saved receipts. Independent implementations agree on all 64 return and opportunity lags. Packet receipts retain per-lag detail for 1–32, which also agrees exactly; they do not store 33–64, so that half cannot be compared directly to saved per-lag values. The precheck is a capability check, not power for this observational comparison.

All 256 records were independently reclassified using inverse permutations, and b/C6/S2/E8 and cutoff membership were recomputed from ciphertext and checked against saved scores; all 64 lag counts and opportunities agree with a separate counter. All count totals, language totals, action histograms, and lag-bin totals reconstruct as disjoint stratum sums. The 16/13 and 132/124 original packet counts reproduce exactly; the sequenced red-team report's 13/9 and 130/126 refer to its distinct fresh cohort, not a conflicting caption for these packets. Step 113's late historical score audit remains a procedural limitation; this later audit does not repair it retroactively.

## Fixed cutoffs and uncertainty

Corner means b ≥ 110.904 and S2 ≤ 66; triple adds C6 ≥ 32.5091324. Onset here means E8 ≤ .227; the 15/66 column is separately labelled sensitivity. Intervals are two-sided exact Clopper–Pearson 95% intervals, descriptive for this fixed prior.

| Common S | n | EN / FI | Corner (95% interval) | Triple (95% interval) | E8 ≤ .227 (95% interval) | E8 ≤ 15/66 (95% interval) |
|---|---:|---:|---:|---:|---:|---:|
| kS = 0 | 132 | 65 / 67 | 9 (3.16–12.55%) | 9 (3.16–12.55%) | 1 (0.019–4.15%) | 1 (0.019–4.15%) |
| kS > 0 | 124 | 63 / 61 | 7 (2.30–11.29%) | 4 (0.886–8.05%) | 0 (0–2.93%) | 0 (0–2.93%) |
| Pooled | 256 | 128 / 128 | 16 (3.61–9.95%) | 13 (2.73–8.53%) | 1 (0.0099–2.16%) | 1 (0.0099–2.16%) |

The one low-E8 packet has E8 = 10/51 = 0.19608 and S2 = 51, below the 66-return reference; it is also a corner and triple. Low E8 with too few returns is not a timing fit. Both stratum E8 central intervals below exclude .227; these are descriptive sample ranges, not a family exclusion or a test of the Eye's regime. EN/FI composition is shown for confounding context; no language-stratified S2 compatibility test was performed.

## Distributions and return timing

Each cell is median [inclusive central 95% endpoints]. Endpoints are sorted one-based ranks ceil(.025 n) and ceil(.975 n); the median averages the middle pair. All E8 values are defined. Ranks are 4/129 for n=132, 4/121 for n=124, and 7/250 pooled.

| Common S | b | C6 | S2 | E8 | Undefined E8 |
|---|---:|---:|---:|---:|---:|
| kS = 0 | 368.432 [168.132, 683.187] | 228.166 [59.039, 524.824] | 103.5 [56, 206] | .59188 [.36364, .83529] | 0 |
| kS > 0 | 112.420 [81.532, 223.276] | 13.749 [−11.075, 94.854] | 103.5 [51, 183] | .62376 [.37419, .80822] | 0 |
| Pooled | 197.031 [86.648, 632.970] | 80.642 [−7.475, 476.692] | 103.5 [53, 192] | .60599 [.37234, .83529] | 0 |

Return counts / opportunities, summed over eligible message pairs and records. Lag 1 starts one position after first divergence; S2 is the sum at lags 1–32, and E8 the ratio of lags 1–8 to S2.

| Common S | 1–4 | 5–8 | 9–16 | 17–32 | 33–64 |
|---|---:|---:|---:|---:|---:|
| kS = 0 | 5,462 / 19,008 | 2,863 / 19,008 | 3,388 / 38,016 | 2,496 / 76,032 | 2,571 / 152,064 |
| kS > 0 | 5,086 / 17,856 | 2,893 / 17,856 | 3,233 / 35,712 | 2,082 / 71,424 | 1,854 / 142,848 |
| Pooled | 10,548 / 36,864 | 5,756 / 36,864 | 6,621 / 73,728 | 4,578 / 147,456 | 4,425 / 294,912 |

## Other mixing and interpretation

The fraction of accepted letter transpositions crossing F/N has median [central 95%] .01759 [.00694, .03009] for kS=0 and .01667 [.00463, .03009] for kS>0; pooled .01667 [.00625, .03009]. The denominator is each key's actual number of accepted transpositions. Across individual stored U_a permutations, 922/3,765 actions in the kS=0 group have at least one F-to-N site (1,043 such sites total), and 3,530/3,531 actions in kS>0 do (5,503 sites total). The action-crossing counts per action are respectively `{0:2843, 1:815, 2:95, 3:10, 4:2}` and `{0:1, 1:2040, 2:1103, 3:304, 4:71, 5:11, 6:1}`. A zero common-shuffle crossing therefore does not imply an unmixed key.

The two strata have very different b and C6 distributions but comparable S2 medians and neither resolves the E8 timing limitation. Mixing these conditional distributions can broaden pooled intervals; the fixed saved strata establish neither causation nor which regime an unknown cipher uses. No new key draws, conditioning, reweighting, fitted classifier, family exclusion or recovered-bit claim was made. No stratum has fewer than 32 records.

## Reproduction and receipts

Run `/Users/vycdev/eyeloop/venv/bin/python results/tc_key_regime_audit_20261029/step139_audit.py` from the repository root with the manifest-authenticated step 113 bulk files in place. It repeats the binding precheck before census; it appends checkpoints and regenerates ignored records. [CENSUS.json](../results/tc_key_regime_audit_20261029/CENSUS.json) contains unrounded values, intervals, independent-check counts, and histogram totals. [GENERATED_MANIFEST.json](../results/tc_key_regime_audit_20261029/GENERATED_MANIFEST.json) pins the derived record table, helper and relevant independent-counter dependencies. One process and single-thread numerical pools were used, within the two-hour measured awake cap. No fresh source, key, classifier, or Eye run occurred.
