# Independent rebuild of Marathon 17 power table — 2026-10-29

The independently implemented, synthetic score-level rebuild reproduces the six historical joint-detection counts and the historical **CAPABILITY FAIL** decision. No readable text appeared. The published numbers were available before this work, so this is independent implementation, not a blind replication. The three saved contrasts are planning proxies, not measurements of BC4, SG4 or LR4, and their count-level realizations need not be physically realizable packets.

Start 18:40:30 UTC; input checkpoint 18:41 UTC; code and selectors frozen 18:42:39 UTC; full output sealed before reading numerical CAPABILITY.json or the legacy power implementation; validation followed. This Mac does not sleep, so elapsed UTC is the measured awake interval. Only one worker was active; numerical thread pools were restricted to one. No Eye input, key fit, fresh cipher group or excluded step 239/248/249/252 output was used.

## Pinning and reconstruction

The exact input allowlist and per-file SHA-256/size receipts are in [INPUTS.json](../results/marathon17_power_independent_20261029/INPUTS.json); the two score files and packet files match their committed study manifests, and the six historical SAVED_PINS entries authenticate. Within each study, 32 distinct noncontrol pilot trial IDs matched by source hash and language, with 16 English and 16 Finnish. The 229 TB3-S0 reference is shared by DP2-S0 and GX-S0; 214 TB3 is paired with DP2. Independent ciphertext recounts of all 160 unique selected packets agree with cached lag counts, opportunities, S2 and E8. For each message pair with positive shared prefix and a mismatch, lag k tests the positions k after the first mismatch, if present; S2 sums lags 1–32, early is lags 1–8, and caps sum the corresponding 8 and 24 opportunities. Supplied synthetic plaintext and keys were used only for physical replay.

## Frozen test and results

[FREEZE.json](../results/marathon17_power_independent_20261029/FREEZE.json) pins code and selectors, stochastic rules, PCG64 seed and array order before the full computation. At each n, 4096 balanced resamples draw all EN indices followed by all FI indices and interleave them; BC4 and SG4 share 229 indices, LR4 uses independent 214 indices. Each arm draws a C-order B-by-n S2-uniform array followed by an early-uniform array, including integer cases. Candidate S2 receives `15 - mean(candidate S2 - reference S2)` with stochastic integer rounding; target early count is `(candidate E8 + mean(reference E8 - candidate E8) - .10) * new S2`, independently stochastically rounded. No invalid count is clipped or dropped. All generated counts passed early and late opportunity caps.

Separate inclusive one-sided sign tests remove ties within 1e-12 and undergo Holm-3 adjustment; strict adjusted p < .01 and a positive mean in each direction are required for joint detection. The saved-score E8 nonzero counts are BC4 30, SG4 32 and LR4 32; their exact raw floors are respectively 2^-30, 2^-32 and 2^-32, with conservative first Holm floors three times those values. Self-pairs have 32 ties and p/floor 1. These are conditional resolution floors, not evidence about actual candidate behavior.

| n | Proxy | E8 / S2 detections | Joint detections / 4096 | Joint power | One-sided 95% lower | Mean E8 decrease / S2 increase | S2-66 containment / 4096 |
|---:|---|---:|---:|---:|---:|---:|---:|
|32|BC4|328 / 3899|289|0.070557|0.064081|0.099680 / 15.052567|3978|
|32|SG4|1855 / 4029|1825|0.445557|0.432692|0.100567 / 15.013855|4054|
|32|LR4|295 / 4065|290|0.070801|0.064315|0.100362 / 14.966843|2615|
|64|BC4|1133 / 4095|1132|0.276367|0.264872|0.100364 / 14.966541|4060|
|64|SG4|3731 / 4096|3731|0.910889|0.903225|0.099849 / 14.984898|4088|
|64|LR4|1151 / 4096|1151|0.281006|0.269450|0.100099 / 14.970524|2474|

The historical rule requires all three lower bounds at least .80. It fails at both sizes, notwithstanding SG4 passing at 64. The seal is [SEAL.json](../results/marathon17_power_independent_20261029/SEAL.json). Historical counts, floors and decisions match exactly; bounds, means and containment match to floating-point precision (two mean values differ by about 1e-17 because of reduction order). No historical record is replaced.

## Validation and limits

All sign counts through n=64 were checked with a separate scalar rational recurrence; ties, all-tied p=1, strict boundary, Holm ordering/ties/monotonicity and invalid values were exercised. The 128-resample control at both n detected the feasible strong shift in all arms in every replicate, and self-pairs stayed tied; 16 pilot resamples per n passed scalar audit. The production finalizer rejected corrupted counts and nonfinite exports; the generic six-cell comparator rejected missing cells and altered counts, bounds, means and containment. The comparator's decision and floor corruption routes were not rehearsed as dedicated pre-seal tests, so the requested complete historical-comparator rehearsal is incomplete; actual decision and floors were independently compared after the seal. No scientific result depends on that rehearsal.

The original scalar audit initially overflowed because NumPy booleans accumulated into fixed-width integers; it was corrected to Python integers and the pilot repeated before freeze. After sealing, the full audit was stopped because repeated compressed-array reads made it unnecessarily slow; an otherwise identical task-owned auditor loads each array once. It recomputed all 24,576 arm verdicts, means, bounds and containment, and checked exact adjusted p-values for 64 fixed replicates per n. The independent site-deck codec decoded and re-encrypted 20 packets / 20,540 characters: first two pairs per language in each source study, including both 229 candidates and their shared reference. [PHYSICAL.json](../results/marathon17_power_independent_20261029/PHYSICAL.json) records IDs.

The second seed 250900001+n produced joint powers 0.072510/0.444336/0.075684 at n32 and 0.274658/0.912109/0.269531 at n64. Every absolute difference from the historical seed lies inside the predeclared approximate three-standard-error binomial simulation band; this is a Monte Carlo consistency check, not a new power guarantee. Fresh-directory regeneration matches every scientific JSON byte and every exported array element. Full comparison, uncertainty bands and ignored bulk file sizes/hashes are in [VALIDATION.json](../results/marathon17_power_independent_20261029/VALIDATION.json). The outputs and physical controls do not authorize a new candidate pilot, family exclusion, actual Eye run, or recovery credit.

NEXT: Add a dedicated pre-seal historical-schema comparator rehearsal covering missing fields, floor and all-arm decision corruption on mock files.
