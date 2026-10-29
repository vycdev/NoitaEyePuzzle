# Step 338 Tier 1 rows

The frozen burst reader score was tested on fresh full-length nine-message groups with unknown continuation edits and matched block-preserving nulls. Both pilot AUCs failed the required 0.75 power threshold, so the main calibration was correctly stopped.

| Hypothesis | Expected observation | Test | Result |
|---|---|---|---|
| Step 327's LF4-over-LF3 composite burst ratio reliably identifies whole groups. | AUC ≥0.75 under S1 or full-window held-out S2. | 32 groups per truth reader; balanced English/Finnish; hierarchical 50/25/25 continuation prior; matched step 304 block nulls. | **UNCLEAR / TOO_WEAK:** S1 AUC 0.728515625; S2 AUC 0.664062500. Main groups per reader: 0. No readable text or key fit. |

Report: notes/BURST_READER_CALIBRATION_20261029.md. Receipts: results/burst_reader_calibration_20261029/. No cipher SIGNAL, Tier 2 promotion or recovery-gate credit.
