# Independent discriminator feature rebuild — step 325

**Verdict: FEATURE_DISCREPANCY.** No readable text appeared or was sought. The study used 64 matched synthetic groups (32 English, 32 Finnish), eight arms, 512 packets, 5,120 full/omission vectors and 5,120 globally relabelled equivalents. All 525,824 characters of the main plants passed independent physical decode and re-encryption.

The sealed comparison has 1,935,360 feature cells: 1,927,526 agree under absolute 1e-12 plus relative 1e-12, including 166,320 nonzero differences inside that tolerance; 7,834 exceed it. The reference uses floating outputs, so count-derived rationals are retained exactly by the independent implementation but cannot all be certified as exact rational agreement against reference floats. 92,160/92,160 integer-valued cells agree exactly. Numerical agreement is not bitwise identity.

Reference relabelling discrepancies beyond tolerance: 0; detector catalogue discrepancies across original and renamed packets: 0. Independent relabelling discrepancies: 0. Semantic differences by block: {'C': 7834}; by arm: {'K0': 1410, 'LF4': 1098, 'LF3': 1116, 'TB3': 1334, 'TB3-S90': 1392, 'K0-independent': 1476, 'FA16': 8}; by omitted index (-1 is full): {'0': 740, '1': 1158, '2': 1176, '3': 756, '4': 802, '5': 852, '7': 852, '6': 780, '8': 718}.

The step 320 producer builds its card bc mask from passages whose two endpoints survive the omission; the frozen fixed-mask protocol instead restricts the full-packet endpoint mask to surviving bodies. The independent direct recount and the 24-site witness in [MASK_WITNESS.json](../results/discriminator_features_independent_redteam_20261029/MASK_WITNESS.json) verify this distinction without changing the initial measurement seal. The witness uses the minimum permitted window length, not a proof of global minimality over all possible carriers. All recorded feature witnesses are independently checked in [WITNESS_VALIDATION.json](../results/discriminator_features_independent_redteam_20261029/WITNESS_VALIDATION.json).

## Omission opportunities

Indices 0–8 retain the original message order. Counts below pool all 512 packets; a zero context-opportunity count is not evidence of consistency. Pair opportunities are all post-divergence clocks.

| Omitted | Pair opportunities | Context opportunities | Packets with no context opportunity | Triple 0 empty | Triple 1 empty | Surviving detector windows |
|---:|---:|---:|---:|---:|---:|---:|
| -1 | 1830400 | 3492 | 298 | 0 | 0 | 15506 |
| 0 | 1463808 | 3478 | 301 | 512 | 0 | 12880 |
| 1 | 1449984 | 1821 | 304 | 512 | 0 | 9424 |
| 2 | 1413632 | 1803 | 309 | 512 | 0 | 9336 |
| 3 | 1438208 | 3475 | 305 | 0 | 0 | 12780 |
| 4 | 1400320 | 3468 | 309 | 0 | 0 | 12809 |
| 5 | 1394176 | 3463 | 312 | 0 | 0 | 12784 |
| 6 | 1414656 | 3477 | 304 | 0 | 512 | 12922 |
| 7 | 1413632 | 3477 | 303 | 0 | 512 | 12735 |
| 8 | 1424384 | 3474 | 307 | 0 | 512 | 12872 |

The direct omission audit passed all 5,120 views, including pair opportunities, literal three-context counts, lost triples and fixed masks. No view had zero pooled pair opportunities. Full-set prefix cuts and endpoint masks remain fixed; the separate induced catalogue removes passages touching the omitted message.

## Complete feature comparison

Each row has 10,240 comparisons. “Float-only” counts nonzero differences within the stated tolerance; max relative error uses the larger absolute value as denominator, with zero for two zeros. ULP distances compare IEEE-754 doubles and can be large near zero. Integer totals cover values represented as integer sufficient statistics, not every rational denominator.

| Feature | Numeric agreement | Float-only | Above tolerance | Integer exact/total | Max abs | Max relative | Max ULP |
|---|---:|---:|---:|---:|---:|---:|---:|
| P.lagbin_00 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_01 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_02 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_03 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_04 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_05 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_06 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_07 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_08 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_09 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_10 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_11 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_12 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_13 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.lagbin_14 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.autocorr_01 | 10240 | 4404 | 0 | 0/0 | 1.1102230246251565e-16 | 2.0274614506796823e-13 | 1198 |
| P.autocorr_02 | 10240 | 4738 | 0 | 0/0 | 1.1102230246251565e-16 | 3.841702346865502e-14 | 262 |
| P.autocorr_03 | 10240 | 5022 | 0 | 0/0 | 1.1102230246251565e-16 | 7.332256004612125e-14 | 425 |
| P.autocorr_04 | 10240 | 5210 | 0 | 0/0 | 5.551115123125783e-17 | 3.7822316554190137e-14 | 229 |
| P.autocorr_05 | 10240 | 5346 | 0 | 0/0 | 5.551115123125783e-17 | 4.596339584980524e-14 | 380 |
| P.autocorr_06 | 10240 | 5318 | 0 | 0/0 | 5.551115123125783e-17 | 3.9274897590587276e-13 | 1985 |
| P.autocorr_07 | 10240 | 5576 | 0 | 0/0 | 5.551115123125783e-17 | 1.9692012709583819e-13 | 1031 |
| P.autocorr_08 | 10240 | 5494 | 0 | 0/0 | 5.551115123125783e-17 | 6.974814199508031e-14 | 603 |
| P.autocorr_09 | 10240 | 5542 | 0 | 0/0 | 5.551115123125783e-17 | 2.0894815418908213e-13 | 1069 |
| P.autocorr_10 | 10240 | 5634 | 0 | 0/0 | 5.551115123125783e-17 | 8.851092240501026e-14 | 401 |
| P.autocorr_11 | 10240 | 5768 | 0 | 0/0 | 5.551115123125783e-17 | 1.170516269765358e-12 | 9665 |
| P.autocorr_12 | 10240 | 6104 | 0 | 0/0 | 5.551115123125783e-17 | 9.599254984642613e-14 | 600 |
| P.autocorr_13 | 10240 | 5844 | 0 | 0/0 | 2.7755575615628914e-17 | 2.5387634702827225e-13 | 1328 |
| P.autocorr_14 | 10240 | 6136 | 0 | 0/0 | 5.551115123125783e-17 | 1.309834808975105e-13 | 1065 |
| P.autocorr_15 | 10240 | 5962 | 0 | 0/0 | 2.7755575615628914e-17 | 1.3067578432078834e-12 | 7370 |
| P.autocorr_16 | 10240 | 6062 | 0 | 0/0 | 2.7755575615628914e-17 | 2.1015698540125065e-13 | 1079 |
| P.run_00 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_01 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_02 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_03 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_04 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_05 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_06 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_07 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_08 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.run_09 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_00 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_01 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_02 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_03 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_04 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_05 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_06 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.gap_07 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.half_0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.ew_0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.half_1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.ew_1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| P.max_run | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| T.triple0_cat0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple0_cat1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple0_cat2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple0_cat3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple0_cat4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple1_cat0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple1_cat1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple1_cat2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple1_cat3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.triple1_cat4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.pooled_cat0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.pooled_cat1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.pooled_cat2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.pooled_cat3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.pooled_cat4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition00 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition01 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition02 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition03 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition04 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition10 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition11 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition12 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition13 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition14 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition20 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition21 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition22 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition23 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition24 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition30 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition31 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition32 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition33 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition34 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition40 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition41 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition42 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition43 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.transition44 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag5 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag6 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag7 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.samecat_lag8 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half0_cat0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half0_cat1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half0_cat2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half0_cat3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half0_cat4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half1_cat0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half1_cat1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half1_cat2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half1_cat3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| T.half1_cat4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin5 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin6 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.recurrence_bin7 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag5 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag6 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag7 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag8 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag9 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag10 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag11 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag12 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag13 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag14 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag15 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.lag16 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.distinct4_mean | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.distinct4_std | 10240 | 4712 | 0 | 0/0 | 2.7755575615628914e-17 | 4.182129043865257e-16 | 3 |
| S.distinct8_mean | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.distinct8_std | 10240 | 3262 | 0 | 0/0 | 2.7755575615628914e-17 | 3.772931560482821e-16 | 2 |
| S.distinct16_mean | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.distinct16_std | 10240 | 2790 | 0 | 0/0 | 2.7755575615628914e-17 | 3.4841995206455895e-16 | 2 |
| S.distinct32_mean | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.distinct32_std | 10240 | 3696 | 0 | 0/0 | 1.3877787807814457e-17 | 3.249752435856662e-16 | 2 |
| S.ngram2_excess | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.ngram2_paircount | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| S.ngram3_excess | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.ngram3_paircount | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| S.context3_opportunities | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| S.context3_consistent_pairs | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| S.context3_consistency | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.context3_has_opportunity | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| S.label_count_bin0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.label_count_bin1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.label_count_bin2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.label_count_bin3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.label_count_bin4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.label_count_bin5 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.label_count_bin6 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.label_count_bin7 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| S.entropy | 10240 | 6818 | 0 | 0/0 | 1.7763568394002505e-15 | 4.589814382169433e-16 | 4 |
| S.collision | 10240 | 8528 | 0 | 0/0 | 2.0816681711721685e-17 | 7.823347741923589e-16 | 5 |
| C.E8 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.S2 | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| C.b | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.bc | 6282 | 0 | 3958 | 0/0 | 77.1669338814662 | 0.1679771141092366 | 1323194435161258 |
| C.flatness | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.T_b | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.T_bc | 6364 | 0 | 3876 | 0/0 | 1037.774956716481 | 0.07345548076945767 | 570522815962253 |
| C.EW_b | 10240 | 5318 | 0 | 0/0 | 3.3306690738754696e-16 | 4.4063017926364966e-16 | 3 |
| C.F_early | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.F_late | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.log_rate_slope | 10240 | 2360 | 0 | 0/0 | 5.551115123125783e-17 | 1.0521699260037908e-12 | 8208 |
| C.R_early_over_R_flat | 10240 | 4434 | 0 | 0/0 | 4.263256414560601e-14 | 4.3049464220159125e-16 | 3 |
| C.R_ratio_defined | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| C.run32_0 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.run32_1 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.run32_2 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.run32_3 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.run32_4 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.run32_5 | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.max_run32 | 10240 | 0 | 0 | 10240/10240 | 0.0 | 0.0 | 0 |
| C.legacy_AC6 | 10240 | 3894 | 0 | 0/0 | 5.551115123125783e-17 | 4.521660750049462e-14 | 288 |
| C.legacy_SHORT_RUN | 10240 | 0 | 0 | 0/0 | 0.0 | 0.0 | 0 |
| C.legacy_GAP_CV2 | 10240 | 4644 | 0 | 0/0 | 8.881784197001252e-16 | 3.7625457728076827e-16 | 3 |
| C.legacy_HAZARD_3_MINUS_1 | 10240 | 5638 | 0 | 0/0 | 5.551115123125783e-17 | 9.537460881821814e-14 | 451 |
| C.legacy_EW_CONTRAST | 10240 | 8376 | 0 | 0/0 | 1.3010426069826053e-17 | 1.4736109117981725e-12 | 11276 |
| C.legacy_AC4_EXCESS | 10240 | 7402 | 0 | 0/0 | 1.1679567903100097e-16 | 8.542990978966324e-12 | 65094 |
| C.legacy_PATTERN3 | 10240 | 6288 | 0 | 0/0 | 5.551115123125783e-17 | 1.218910270702909e-12 | 7409 |

The machine-readable [189-row table](../results/discriminator_features_independent_redteam_20261029/FEATURE_ERRORS.csv), [comparison receipt](../results/discriminator_features_independent_redteam_20261029/REFERENCE_COMPARISON.json), and ignored bulk manifest retain the full arm/view breakdown and per-feature witnesses. The [ordered names and definition choices](../results/discriminator_features_independent_redteam_20261029/DEFINITION_FREEZE.json), [implementation seal](../results/discriminator_features_independent_redteam_20261029/IMPLEMENTATION_SEAL.json), and [measurement seal](../results/discriminator_features_independent_redteam_20261029/MEASUREMENT_SEAL.json) pin the chronology and inputs. The producer code was first opened after the independent seal. Shared public factories, corpora, and written definitions limit independence.

The 64-packet pilot covered 640 views plus relabellings, physically replayed 65,728 characters, and byte-replayed its seeds. Its measured extraction/rebuild time was 554.4 seconds; the pre-main forecast was 9216.1 seconds including delivery, within the 9516.5 seconds then remaining. The full main finalizer re-extracted every row and verified the reloaded result; the clean seed replay and regenerated tables are recorded in [REGENERATION.json](../results/discriminator_features_independent_redteam_20261029/REGENERATION.json).

Prechecks included 3,844 exhaustive binary-string detector pairs, 511 binary run/gap strings, all 189 values on an all-equal full-shaped carrier, cutoff/partition/context/ratio fixtures, and the same-route success, discrepancy, undefined and capped branches with 11 corruptions. The independent result has finite-input scope: it does not validate classifiers, source exchangeability, family odds, a proposed ceiling, or any other running study. No Eye input, fitted key, family selection, actual-bit removal or recovery-gate credit occurred.

A Python bytecode cache was transiently created in the task results directory outside generated; it was removed and subsequent caches were directed into generated. One worker and numerical pools of one were used. The authorized git push is the only external write.

Reproduce the synthetic fixtures with `precheck.sh` in the results directory; `regenerate.sh` replays all packet seeds and physical plants and regenerates independent tables, using fresh output paths. `compare_reference.py` and `render_report.py` regenerate the comparison and this report from sealed rows. Existing generated output paths must be cleared or renamed before commands that create new files.

NEXT: Correct the producer omission mask against the frozen full-packet convention and prospectively validate the correction on fresh synthetic packets.
