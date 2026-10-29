# Step 105 lane 2 pending Tier 1 rows

The Eye’s fixed C6 split was reproduced, but the proposed static-versus-continuation statistic failed its required power check and could not classify the Eye. The two decodable hybrid sweeps finished with the frozen reading WEAK; no readable Eye text appeared, and the UR pair-mask check reported NO CODE ISSUE.

| Idea | Hypothesis / expected observation | Test | Result | Numerical receipt |
| --- | --- | --- | --- | --- |
| Static label geometry | Static bias has higher cross-versus-within C6 than carried continuation | Saved m8/m12/m16/m20, UR/SR and C3-16; frozen X with b-selected power gate | UNCLEAR: TOO WEAK | Eye in=7.20776; cross=25.3014; X=-8.8361; pooled all AUC m8=0.669159 m16=0.587776 |
| Weak static preference plus finite-m deck | Retain structure/S2 while raising b and C6 | 12 frozen hybrid cells ; 64 pilot, 128 screen, 256 fresh confirmation | UNCLEAR: WEAK; no cipher SIGNAL | screen 5; confirm 2; all generated 2,160; independent 32 |
| UR pair-mask audit | Equal T_b/T_bc may reflect identical masks | Recompute 256 saved packets with local card scorer and independent counters | NOTHING: NO CODE ISSUE | per-packet equality 254/256, no detector hits 254/256, median 6849.61 |

Exact report: notes/STATIC_LABEL_BIAS_20261029.md; receipts: results/static_label_bias_20261029/. No ledger/map build or edits from this side lane.
Confirmed Hb-m20: corner 174/256, triple 144/256, S2 median 36; Hb-m16: 98/256, 68/256, S2 median 46. Both pass every scalar interval and S2 containment; all six structure counts are 0/256 and JOINT fails.
