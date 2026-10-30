# K0 classification feature-block attribution — step 394

No readable Eye plaintext appeared. These are descriptive probabilities under the exposed, fitted synthetic mixture; block effects do not establish causal cipher evidence or family posterior odds. No verdict or weight is revised.

New Eye leave-one-message-out vectors: **UNAVAILABLE**; the nine vectors were not saved. No raw Eye input was read.

| Set / removed block | K0 probability | Change from refit baseline | K0 typicality | K0 distance | Top / runner-up | Test accuracy | Test ECE |
|---|---:|---:|---:|---:|---:|---:|---:|
| out/baseline | 0.995162660 | +0.000000000 | 0.053846154 | 261.123463 | 338.1656 | 0.660714 | 0.044749 |
| out/drop-P | 0.998484465 | +0.003321805 | 0.069230769 | 150.092645 | 1673.0202 | 0.522321 | 0.057917 |
| out/drop-T | 0.397276597 | -0.597886063 | 0.084615385 | 137.861766 | 1.6832 | 0.640625 | 0.027890 |
| out/drop-S | 0.983311406 | -0.011851254 | 0.023076923 | 222.036015 | 118.8147 | 0.593750 | 0.015603 |
| out/drop-C | 0.995162660 | +0.000000000 | 0.053846154 | 261.123463 | 338.1656 | 0.660714 | 0.044749 |
| all/baseline | 0.979393897 | +0.000000000 | 0.023076923 | 591.407486 | 85.2425 | 0.665179 | 0.044365 |
| all/drop-P | 0.984628185 | +0.005234288 | 0.023076923 | 460.781756 | 88.7734 | 0.613839 | 0.049729 |
| all/drop-T | 0.357577840 | -0.621816057 | 0.023076923 | 448.976144 | 1.3721 | 0.658482 | 0.031825 |
| all/drop-S | 0.888868469 | -0.090525427 | 0.023076923 | 542.715066 | 10.6374 | 0.629464 | 0.019226 |
| all/drop-C | 0.995162660 | +0.015768763 | 0.053846154 | 261.123463 | 338.1656 | 0.660714 | 0.044749 |

All seven calibrated probabilities follow in order K0, LF4, LF3, TB3, FA16, SR12, TB3-S90.

| Set / block | Probabilities |
|---|---|
| out/baseline | 0.99516266, 0.00114839, 0.00294283, 0.00031822, 0.00022318, 0.00001454, 0.00019018 |
| out/drop-P | 0.99848447, 0.00003453, 0.00007155, 0.00058070, 0.00022019, 0.00001175, 0.00059682 |
| out/drop-T | 0.39727660, 0.16473697, 0.23603037, 0.03049749, 0.15185573, 0.00126099, 0.01834185 |
| out/drop-S | 0.98331141, 0.00827600, 0.00518042, 0.00145030, 0.00000136, 0.00069665, 0.00108386 |
| out/drop-C | 0.99516266, 0.00114839, 0.00294283, 0.00031822, 0.00022318, 0.00001454, 0.00019018 |
| all/baseline | 0.97939390, 0.00801361, 0.01148950, 0.00036148, 0.00049037, 0.00004917, 0.00020197 |
| all/drop-P | 0.98462818, 0.01109148, 0.00258358, 0.00073072, 0.00048520, 0.00006561, 0.00041523 |
| all/drop-T | 0.35757784, 0.18373027, 0.26060717, 0.01000082, 0.18042914, 0.00035438, 0.00730038 |
| all/drop-S | 0.88886847, 0.08356046, 0.02349167, 0.00202277, 0.00002890, 0.00061916, 0.00140858 |
| all/drop-C | 0.99516266, 0.00114839, 0.00294283, 0.00031822, 0.00022318, 0.00001454, 0.00019018 |

Original saved baseline K0 out/all: 0.995162660 / 0.979393897; typicality 0.053846154 / 0.023076923. Differences from the independently refitted baselines are reported in BASELINE.json and reflect numerical refitting, if any.

Each row independently uses the original grouped folds, five-penalty summed-loss multinomial selection, train-only scaling, cross-calibration and per-arm shrinkage reference. Out/drop-C is the identity. Full model and test performance receipts, including K0/LF synthetic mean probabilities, feature names, convergence certificates and independent replay, are in RESULTS.json and generated artifacts. Finite reference rank uses (less + 0.5 equal + 0.5)/(n + 1).

All results are conditional on the exposed cohorts, model and feature bank. No new test campaign, key fitting, or recovery-gate credit is claimed.

## Synthetic test details

The entries below are means of calibrated K0, LF4 and LF3 probabilities for each true synthetic arm. Seven-arm summaries are in RESULTS.json; the K0-independent control is excluded from accuracy and ECE as in step 346. No uncertainty interval was needed for these descriptive point summaries.

| Row | True K0: K0 / LF4 / LF3 | True LF4: K0 / LF4 / LF3 | True LF3: K0 / LF4 / LF3 |
|---|---|---|---|
| out/baseline | 0.65400 / 0.05861 / 0.13674 | 0.10342 / 0.36863 / 0.26430 | 0.14470 / 0.28204 / 0.32010 |
| out/drop-P | 0.41439 / 0.12000 / 0.17215 | 0.11879 / 0.26034 / 0.25981 | 0.18080 / 0.23816 / 0.23040 |
| out/drop-T | 0.58734 / 0.07311 / 0.13274 | 0.12252 / 0.36704 / 0.27047 | 0.14591 / 0.28391 / 0.34427 |
| out/drop-S | 0.64585 / 0.05384 / 0.12225 | 0.10844 / 0.34655 / 0.28488 | 0.14271 / 0.26014 / 0.31940 |
| out/drop-C | 0.65400 / 0.05861 / 0.13674 | 0.10342 / 0.36863 / 0.26430 | 0.14470 / 0.28204 / 0.32010 |
| all/baseline | 0.65105 / 0.05622 / 0.13511 | 0.09894 / 0.43058 / 0.28250 | 0.13841 / 0.29911 / 0.32690 |
| all/drop-P | 0.58581 / 0.06353 / 0.15789 | 0.08967 / 0.40168 / 0.33484 | 0.15388 / 0.30744 / 0.29608 |
| all/drop-T | 0.61169 / 0.07514 / 0.14029 | 0.11140 / 0.43843 / 0.27572 | 0.13123 / 0.29550 / 0.34682 |
| all/drop-S | 0.64022 / 0.05277 / 0.12774 | 0.09995 / 0.39501 / 0.30398 | 0.13717 / 0.28404 / 0.32125 |
| all/drop-C | 0.65400 / 0.05861 / 0.13674 | 0.10342 / 0.36863 / 0.26430 | 0.14470 / 0.28204 / 0.32010 |

## Controls, provenance and limits

The saved baseline and refitted baseline logits and probabilities agree exactly on this machine; the largest distance discrepancy is 2.5e-12, caused by floating-point evaluation order. Original reproduction maximum probability discrepancy is 0 and typicality discrepancy 0. All ten complete model/reference rebuilds agree exactly; independent final-model gradients peak at 9.13e-10, and every logged fit gradient is at most 9.66e-09. Direct softmax and finite-rank replay pass.
The 32-training/16-test group pilot had independent gradient 1.61e-11, probability discrepancy 5.55e-16, zero rebuild discrepancy, and doubled forecast 1586.0s versus 10464.4s remaining. The first attempted final run was stopped after two unsealed rows because the pilot receipt initially omitted independent probability replay; the pilot was completed and all final rows refit from the start before sealing.

The original 128 training groups, saved 64-group test cohort, final models and named saved Eye vector were authenticated against step 346 input/manifest receipts and the repository copy; no input reconstruction was needed. The 189 ordered names, exact set differences, input hashes and group identities are in INPUTS_AND_MATRIX.json and PILOT_GROUP_SEAL.json; model seals precede scoring. Out/drop-C and all/drop-C have exactly the same results as out/baseline. Empty subsets: none. Constant retained training features by row:
- out/baseline: S.recurrence_bin0, S.lag1.
- out/drop-P: S.recurrence_bin0, S.lag1.
- out/drop-T: S.recurrence_bin0, S.lag1.
- out/drop-S: none.
- out/drop-C: S.recurrence_bin0, S.lag1.
- all/baseline: S.recurrence_bin0, S.lag1.
- all/drop-P: S.recurrence_bin0, S.lag1.
- all/drop-T: S.recurrence_bin0, S.lag1.
- all/drop-S: none.
- all/drop-C: S.recurrence_bin0, S.lag1.

The saved model coefficients and reference arrays are not inferred from Eye data; each row is fitted anew on the same exposed synthetic cohort. An attribution shift is dependence under this mixture and cannot establish causal cipher structure. No new null campaign, LOMO inference, feature extraction, key fit, posterior odds, new classifier verdict, recovery-gate credit or readable plaintext is claimed.

Start 2026-10-30 00:43:15 UTC; model seal 2026-10-30T01:03:08.076293+00:00; reconstruction checkpoint recorded in CLOCK.jsonl. One numerical worker and thread pools fixed to one. All task writes are local to the owned results and note paths; no shared ledger or map was modified. The complete regeneration route and ignored-bulk manifest are in REPRODUCE.md and GENERATED_MANIFEST.json.
