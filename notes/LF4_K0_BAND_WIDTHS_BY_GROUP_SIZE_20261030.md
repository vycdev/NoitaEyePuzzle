# LF4-TC6 versus K0 band widths by group size — step 564

**SEPARATES_BY_16**, descriptive and conditional on the saved synthetic groups. E8 gives 99.1%, 99.95%, and 100% held-out bootstrap-cohort classification accuracy at 8, 16, and 32 groups. No readable text appeared or was sought.

The 95% bands below are nearest-rank 2.5 / 50 / 97.5 percentiles of 2,000 independently resampled cohort medians per family and size. Whole groups are sampled with replacement, with equal English and Finnish counts. Seed 56420261030; the first 1,000 resamples per family train one threshold and direction per statistic, and the last 1,000 per family are scored with equal family weights. This is an honest split of resamples, but train and test reuse the same original groups: it is not a fresh-source or held-out-group accuracy estimate. K0 uses the fixed 384-group all-book allocation and LF4-TC6 uses the 32 saved step 381 main groups; the distinct source allocations, reused books and limited LF4 sample affect the comparison. Step 515 used disjoint actual cohort medians and a separate paired-block bootstrap; these new balanced resamples are not its disjoint-cohort bands.

|Size|Family|S2|E8|Late − early occupancy|
|---:|---|---|---|---|
|8|LF4-TC6|50.5 / 61.5 / 82|0.1 / 0.18519 / 0.29073|0 / 0.03472 / 0.07639|
|8|K0|61 / 79 / 102.5|0.32448 / 0.4143 / 0.51525|-0.04861 / 0.01389 / 0.06944|
|16|LF4-TC6|54 / 61.5 / 72.5|0.11111 / 0.18276 / 0.27285|0.01389 / 0.03472 / 0.06597|
|16|K0|65 / 78.5 / 96.5|0.34944 / 0.41613 / 0.48036|-0.03819 / 0.01389 / 0.05208|
|32|LF4-TC6|54 / 61.5 / 71|0.13534 / 0.18276 / 0.24286|0.01389 / 0.03472 / 0.05556|
|32|K0|67 / 78.5 / 91|0.36553 / 0.41404 / 0.46354|-0.02431 / 0.01389 / 0.04514|

|Size|Statistic|95% interval intersection|Held-out accuracy|
|---:|---|---|---:|
|8|S2|61–82|84.00%|
|8|E8|none|99.10%|
|8|delta|0–0.06944|72.40%|
|16|S2|65–72.5|89.55%|
|16|E8|none|99.95%|
|16|delta|0.01389–0.05208|77.35%|
|32|S2|67–71|94.40%|
|32|E8|none|100.00%|
|32|delta|0.01389–0.04514|82.30%|

Interval intersection is the overlap of the two central intervals, not overlap probability. Thresholds and counts are in BANDS.json; the verdict uses S2, E8 and occupancy difference. Although E8 exceeds 90% at size 8, the requested verdict categories begin at 16.

|Size|Family|S2 66|E8 .227|Early 4/144|Late 11/144|Difference 7/144|
|---:|---|---|---|---|---|---|
|8|LF4-TC6|inside|inside|inside|inside|inside|
|8|K0|inside|outside|outside|inside|inside|
|16|LF4-TC6|inside|inside|inside|inside|inside|
|16|K0|inside|outside|outside|outside|inside|
|32|LF4-TC6|inside|inside|outside|inside|inside|
|32|K0|outside|outside|outside|outside|outside|

Eye scalars are published descriptive placements in synthetic median bands, not a fit or a probability of origin. E8 uses the requested rounded .227 for placement; the counter control uses exact 15/66. Recurrent occupancy counts all existing ticks: for each eligible body pair, find the first mismatch after a nonempty common prefix, then count equalities and opportunities at offsets 1–4 and 5–8; S2 counts lags 1–32 and E8 is hits at 1–8 divided by S2. Each family’s group statistic is computed before the cohort median. Early and late bands, as well as threshold results for those two components, are in BANDS.json.

Controls specified expected values in EXPECTED.json before execution. The committed step 487 projection hash matches f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d and reproduces 66, 15/66, 4/144 and 11/144; two saved groups per source match their S2, E8 and early/late hits. The independently written counter also matches every saved group’s entire 64-lag counts and opportunities (32 TC6, 384 K0). No fixes or failed controls. The LF4 main packets and scores are available and their hashes are recorded, so regeneration was unnecessary. K0 stream matches 98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5. All per-group source files remain in their read-only lanes.

Empty-directory rebuild recomputes both per-group rows and all band tables from original inputs, with parsed canonical JSON equality; REBUILD.json records PASS. See DATA_RECEIPT.json, CONTROLS.json, BANDS.json, and CLOCK.jsonl. Start 2026-10-30 07:11:09 UTC, one worker and one numerical thread; clock checkpoints and all generated files are local to this lane. No key fitting, recovery-gate credit, family exclusion or new cipher signal is claimed.

NEXT: Repeat the frozen E8 threshold comparison on independently generated LF4-TC6 and K0 groups with matched book and language allocations and held-out original groups.
