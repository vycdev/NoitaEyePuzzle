# Saved sparse-chart lag and run census — 29 October 2026

**Complete descriptive census, with two disclosed preparation violations. No readable text appeared or was sought.** All 336 authenticated synthetic packets were independently enumerated with two counters and supplied-key physically decoded and re-encrypted. There were no runs of 13 or more in lags 1–64. This is an informed reconstruction, not a new test, Eye fit, recovery attempt, mechanism selection or family-weight update.

The first execution accidentally displayed part of one historical packet's measurement fields before closing the new stream. It also read step 283's physical helper outside the requested source-clone read scope. Neither can be undone: the results are not technically blind, and the separately written physical implementation is not source-blind. The initial execution stopped prematurely; on owner direction the preparation and remaining stages were completed. Step 283 outcomes were already publicly known in the supplied notes. No Eye arrays, actual Eye bits, private fixture or game data were accessed.

## Coverage and framing

The original four job lists and original packet/score streams matched their committed manifest and closed-seal SHA256/size pins. Regenerated duplicates were not counted. Every job and packet identity is in [INVENTORY.csv](../results/sparse_chart_saved_lag_census_20261029/INVENTORY.csv); each trial group has one source hash and one base-key hash across its arms.

| Stage | Groups | Packets | Arms | Available TB3/K1W8/K2W8 triples |
|---|---:|---:|---|---:|
| Development | 8 | 96 | TB3; nine chart cells; TB8 and SP0 diagnostics | 8 |
| Screen | 16 | 48 | TB3, K1W8, K2W8 | 16 |
| Calibration | 32 | 96 | TB3, K1W8, K2W8 | 32 |
| Binding pilot | 32 | 96 | TB3, K1W8, K2W8 | 32 |

Only 264 packets belong to the three selected comparison arms. Development's other six chart cells and TB8/SP0 diagnostics are reported separately, not discarded or pooled into the selected-arm cohort. The four stages are not combined as a fresh sample. The charts use a TC8 persistent core while TB3 uses TC16: a paired difference changes both core and chart and cannot be attributed to chart sparsity. Calibration and development remain separate from binding pilot evidence; step 283's binding result remains NONE.

For each unordered pair with a positive shared prefix and genuine first mismatch `d`, the counters enumerate all same-clock equalities at lags 1–64 after `d`; missing positions are unavailable opportunities and break runs. Maximal runs are clipped to that window and cannot join across pairs. Counts divided by opportunities are **occupancy rates**, including later returns, not first-return hazards. S2 is the number of returns in lags 1–32, early is the number in 1–8, and E8 is early/S2. With no opportunities S2 is missing; with opportunities and no returns it is zero. Step 155's two fractions, weighted log-rate slope and unsmoothed early/flat ratio follow [SPEC.json](../results/sparse_chart_saved_lag_census_20261029/SPEC.json). Run RF is the fraction of all 1–64 returns in runs of at least two; it is distinct from the early/flat ratio and undefined with zero returns.

## Selected-arm results

The five bins are 1–4 / 5–8 / 9–16 / 17–32 / 33–64. Rates here are pooled counts divided by pooled opportunities. The median values are medians of packet statistics, not statistics recomputed from pooled counts. [TABLES.csv](../results/sparse_chart_saved_lag_census_20261029/TABLES.csv) supplies all 12 development arms and the selected arms in each stage, separately for EN, FI and balanced pooled strata, with exact fractions, counts, opportunities, packet-ratio means, marginal ranges, run histograms and undefined counts. The closed bulk table retains all 64 individual lag counts and opportunities and every packet-level value.

| Stage | Arm | n | Five pooled occupancy rates | Median S2 / E8 | Median Lmax / RF | Max run |
|---|---|---:|---|---|---|---:|
| Development | TB3 | 8 | .1033 / .0486 / .0187 / .0189 / .0165 | 37 / .5479 | 2 / .1365 | 3 |
| Development | K1W8 | 8 | .0990 / .1224 / .0621 / .0414 / .0168 | 65.5 / .4238 | 2.5 / .2068 | 5 |
| Development | K2W8 | 8 | .0694 / .0747 / .0464 / .0421 / .0170 | 52.5 / .3301 | 2 / .0985 | 4 |
| Screen | TB3 | 16 | .0551 / .0477 / .0321 / .0161 / .0140 | 30.5 / .4492 | 2 / .0815 | 5 |
| Screen | K1W8 | 16 | .0972 / .0942 / .0638 / .0293 / .0178 | 65.5 / .4471 | 3 / .1990 | 6 |
| Screen | K2W8 | 16 | .0890 / .0751 / .0551 / .0257 / .0184 | 50.5 / .4271 | 3 / .2034 | 6 |
| Calibration | TB3 | 32 | .0786 / .0510 / .0270 / .0190 / .0150 | 34 / .4523 | 2 / .1082 | 7 |
| Calibration | K1W8 | 32 | .0768 / .0933 / .0825 / .0360 / .0183 | 68.5 / .3316 | 3 / .1732 | 7 |
| Calibration | K2W8 | 32 | .0677 / .0727 / .0780 / .0360 / .0169 | 62.5 / .3295 | 3 / .1601 | 6 |
| Pilot | TB3 | 32 | .0640 / .0365 / .0270 / .0164 / .0143 | 32 / .4410 | 2 / .0466 | 4 |
| Pilot | K1W8 | 32 | .0955 / .0911 / .0771 / .0305 / .0164 | 61.5 / .4178 | 3 / .1561 | 5 |
| Pilot | K2W8 | 32 | .0786 / .0822 / .0693 / .0316 / .0162 | 54 / .3609 | 2 / .1326 | 6 |

All twelve selected stage/arm cells have median N4 and N8 of zero. Pilot median step 155 marginals in order F_early / F_late / slope / early-over-flat are TB3 **.2440 / .3150 / −.0466 / 3.5833**, K1W8 **.2127 / .2466 / −.0592 / 4.6608**, and K2W8 **.1569 / .2835 / −.0404 / 3.3912**. The individual packet distributions, including the rare nonzero N4 and all zero N8 values, are retained in the bulk tables.

For the actual matched triples, median TB3-minus-arm E8 differences for K1W8 / K2W8 are development **+.0944 / +.2151**, screen **−.0128 / −.0226**, calibration **+.1027 / +.1722**, and pilot **+.0496 / +.0667**. These are descriptive paired medians, not p-values. All 176 individual contrasts, including S2 and Lmax, are retained in the generated paired table.

## Runs and uncertainty

The maximum run over all arms, including unscored zero-chart diagnostics, was **5 / 6 / 7 / 6** in development / screen / calibration / pilot, with **0/336 packets** containing a run of at least 13. This exactly matches step 283's four-stage all-packet audit. The 320 scored packets also match the historical full run fields under the present lags 1–64 definition. The historical all-packet summary itself does not state its window, so the match alone does not establish its convention for the 16 unscored controls. A separately recorded lags 1–63 sensitivity also has the same four maxima and zero 13-runs; it is not substituted for the frozen 1–64 result. [Window receipt](../results/sparse_chart_saved_lag_census_20261029/SUPPLEMENTAL_QUALIFICATION.json).

For a group-level event within each language, the exact two-sided 95% Clopper–Pearson interval for zero events is **[0, .602365]** at n=4, **[0, .369417]** at n=8, and **[0, .205907]** at n=16. These reference intervals assume independent groups sharing a common event probability within that language and arm. Fixed balanced pooled strata are not automatically iid, and no binomial intervals are placed on dependent pair-position opportunities. Ranges in the tables describe the saved packets; no bootstrap or new significance test was used. The intervals and finite distributions are conditional on these books, source law and key prior.

## Qualification and discrepancies

The new pair/packet stream closed at 20:44:04 UTC with SHA256 `9620b190e8011e1133d000ba7fda0f4aa0849b1411813bf7196f2ab043718f00`, before the historical comparison. Both counters agree on all 336 packets; supplied-key checks decode and re-encrypt **345,072 characters**, verify 83-card action permutations, TC16/TC8 action composition, reader/chart legality and guard counts. [Closed seal](../results/sparse_chart_saved_lag_census_20261029/CLOSED_SEAL.json).

The full-shaped 336-row synthetic rehearsal exercised the actual exporter, semantic comparator, report, 63 language/pooled tables, 176 paired rows and clean rebuild. It rejected eight missing/duplicate/truncated/altered/wrong-stage cases, including a rehashed semantic alteration. It covered 8,190 short binary masks, interrupted opportunities, a lag-64 boundary, zero/missing ratios, 13- and 17-run plants and breaks, and actual finalizer detection of the planted lag/run changes. Beta-CDF endpoint checks passed at n=4/8/16. The first two trial groups per stage formed the disclosed 42-packet capability subset; physical roundtrips and counters passed for **43,134 characters**. A conservative forecast including the 1,200-second delivery reserve was below the cap. [Preparation](../results/sparse_chart_saved_lag_census_20261029/PREPARATION_RECEIPT.json), [pilot](../results/sparse_chart_saved_lag_census_20261029/PILOT_RECEIPT.json), [freeze](../results/sparse_chart_saved_lag_census_20261029/FREEZE.json).

The clean owned rebuild independently reconstructed **12,096 pair bit vectors** and all 63 tables and 176 paired rows from the closed stream; exact counts and fractions matched, with a 1e−12 absolute tolerance for floating values and interval endpoints. [Clean audit](../results/sparse_chart_saved_lag_census_20261029/CLEAN_AUDIT.json).

The frozen initial historical comparator incorrectly compared deleted-pair historical values to full-packet values and skipped fraction-valued fields, producing **414 spurious discrepancies**; its original [inventory](../results/sparse_chart_saved_lag_census_20261029/DISCREPANCY_INVENTORY.json) is preserved. A separately written **post-seal** comparator with synthetic mismatch/missing controls compares full to full and deleted to deleted. It finds **0 mismatches in 320 scored packets**, including every available 64-lag count, five-bin count/opportunity, S2, E8, four marginals and run statistic for both readings. The 16 development TB8/SP0 packets have no historical per-packet score rows; historical score rows do not contain per-lag opportunities or deleted E8 fractions. The corrected comparator was built after closure and is not claimed to have been frozen beforehand. [Corrected comparison](../results/sparse_chart_saved_lag_census_20261029/POSTSEAL_COMPARISON.json).

The study started 20:33:27 UTC; the resumed work used the same conservative awake clock and a single worker with numerical pools set to one. Stage timestamps are in [STAGE_CLOCK.jsonl](../results/sparse_chart_saved_lag_census_20261029/STAGE_CLOCK.jsonl). Bulk records, tables, fixture outputs and logs remain in ignored task-local storage with [hash/size manifest](../results/sparse_chart_saved_lag_census_20261029/GENERATED_MANIFEST.json) and [reproduction commands](../results/sparse_chart_saved_lag_census_20261029/REPRODUCE.md). No historical replay writer, other-clone write, login, download, external post, game, power setting or unrelated process action occurred. No shared ledger or map was edited.

NEXT: Rebuild the same descriptive census with a comparator frozen before measurement and no early historical-field exposure, if an independent ordering audit is needed.
