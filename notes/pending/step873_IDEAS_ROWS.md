# Step873 pending Tier1 rows

The independently rebuilt I_ARC agrees after uncapping 866’s raw closure counts; its iid expectation bound survives, and the 64-key source correction is too small to bridge it. The frozen single-packet test ends FAILED_CONTROL; the Mahalanobis KS calibration fails and neither statistic reaches .80 power, so no main or Eye placements run.

|ID / tier|Test|Result|Scope|
|---|---|---|---|
|873-rebuild / Tier1|Independent I_ARC encoder/decoder/observer;1,024 fresh vs8664,096 and8721,024.|38 Holm tests pass after exact closure recount;634/4,096 historical rows capped69.|Synthetic, conditional source/key prior; four development rows retired.|
|873-bound / Tier1|FIFO3/4 exact startup bound red-team.|1,504 exhaustive cases +12,000 intermediate keys +64 full-size keys,0violations; A27 correction+1.239±1.160; A30+0.022±1.355.|Mean bound survives; key-cluster SE, not a one-draw bound.|
|873-power / Tier1|One-observation gap-tail/Mahalanobis test,11-gap selection paid.|T_max power0.396484; T_maha0.493164; FAILED_CONTROL.|No readable text, Eye fit, recovery credit or executor weight change.|

Report: [GAP_MISS_REDTEAM_20261102](../GAP_MISS_REDTEAM_20261102.md). Compact receipts: results/gap_miss_redteam_20261102/.

Unbuilt: synthetic selection-aware joint-gap test; detectable-effect/power curve across priors; historical exact closure-export audit. None started.
