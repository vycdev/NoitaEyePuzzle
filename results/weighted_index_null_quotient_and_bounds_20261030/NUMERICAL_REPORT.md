# Exact weighted-index finite census

21 frozen cases: 2508 feasible full states, 229 augmented states; every lift checked.
All kernel and horizon comparisons are exact rational equalities, with maximum discrepancy 0.

| Case | Full P | Augmented | Lifts | Full components | Completion products |
|---|---:|---:|---:|---:|---|
| fresh_N3_remainder1 | 6 | 6 | 1 | 1 | 12,48 |
| fresh_N3_remainder2 | 6 | 6 | 1 | 1 | 12,48 |
| fresh_N3_equal | 6 | 3 | 2 | 1 | 12,48 |
| fresh_N3_disconnected | 2 | 2 | 1 | 2 | 1 |
| fresh_N4_remainder1 | 18 | 9 | 2 | 1 | 12,48 |
| fresh_N4_remainder2 | 18 | 9 | 2 | 1 | 12,48 |
| fresh_N4_equal | 18 | 3 | 6 | 1 | 12,48 |
| fresh_N4_disconnected | 2 | 2 | 1 | 2 | 1 |
| fresh_N5_remainder1 | 72 | 12 | 6 | 1 | 12,48 |
| fresh_N5_remainder2 | 72 | 12 | 6 | 1 | 12,48 |
| fresh_N5_equal | 72 | 3 | 24 | 1 | 12,48 |
| fresh_N5_disconnected | 4 | 2 | 2 | 2 | 1 |
| fresh_N6_remainder1 | 360 | 15 | 24 | 1 | 12,48 |
| fresh_N6_remainder2 | 360 | 30 | 12 | 1 | 12,48 |
| fresh_N6_equal | 360 | 3 | 120 | 1 | 12,48 |
| fresh_N6_disconnected | 12 | 2 | 6 | 2 | 1 |
| fresh_N5_fixed | 12 | 6 | 2 | 1 | 4 |
| fresh_N3_zero_completion | 4 | 4 | 1 | 1 | 0,1 |
| fresh_N6_three_classes | 360 | 90 | 4 | 1 | 12,48 |
| fresh_N6_empty | 720 | 6 | 120 | 1 | 216 |
| fresh_N4_zero_support | 24 | 4 | 6 | 24 | 216 |

## Fixed production-size arithmetic only

N=83, M=2^32: remainder 77; one-index TV 231/178241142784; ordered-pair TV 76394583347313/31769904980946275270656.
At h=2048, pre-fill endpoint/path TV <= 76394583347313/15512648916477673472 <= 0.000004924663979610.
At h=8192, pre-fill endpoint/path TV <= 76394583347313/3878162229119418368 <= 0.000019698655918440.

No production packet was read. The proposal-only bound does not include actual weighted fills.
The symbolic worst-case production success lower gives only conditional TV <= 1; no informative conditional estimate or fixed-PRNG probability is claimed.
No readable text was sought or appeared; all carriers use artificial integer labels.
