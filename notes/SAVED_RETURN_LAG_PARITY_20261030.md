# Saved return lag parity — step 713, incomplete pre-census

No readable text appeared or was sought. This synthetic-only task stopped before the census: the required complete report-consumer controls, timing pilot and physical validations were not implemented in this run. This is an implementation shortfall, not an external-data blocker or a measured timeout. Consequently there are no parity estimates, uncertainty intervals or family conclusions; the pre-census release condition was not met.

Start 2026-10-30 12:55:10 UTC; precheck and fixture checkpoint 12:57:09 UTC. The 3-hour awake cap and 20-minute delivery reserve were not exhausted. One Python worker at a time; no Eye input, fit, fresh family/source draw or running output was used.

## Saved input precheck

The saved jobs, packets and rows match their historical manifest in size and SHA-256; the exact pins and join counts are in [PRECHECK.json](../results/saved_return_lag_parity_20261030/PRECHECK.json). Each of K0, R_6_3 and its supplementary own-null has 4,096 distinct identities and every packet has a matching row. Their 4,096 block identities have matching saved source hashes, language and book metadata; null parent IDs match. The nine body lengths are 98, 102, 117, 101, 136, 123, 118, 119, 113 for all 12,288 groups. There are 2,048 English and 2,048 Finnish blocks over three English and six Finnish books. This check does not independently recompute source or key hashes or establish physical correctness. Historical lag arrays were not recounted.

## Controls and scope

[CONTROLS_PARTIAL.json](../results/saved_return_lag_parity_20261030/CONTROLS_PARTIAL.json) records literal and event-table single-pair checks against explicit 64-element expected arrays for no fork, zero fork, unequal lengths, first opportunity, lags 8/9, 32/33 and 64/65, missing E8, all returns, and equal S2 with reversed parity. A two-pair fixture has identical per-lag occupancy counts but different first-event counts and risk sets. These are preliminary fixtures, not an instrument validation. No complete serialized allocation/report consumer, mutation suite, full-allocation sensitivity rehearsal, pilot, independent physical re-encryption, seed replay, bootstrap or rendering reconstruction was completed. No census was run.

The event definition to implement is the first mismatch f only, excluding f=0 and f=min(lengths); k=1..64 is eligible when f+k<min(lengths), with equality as the hit. Occupancy and first-return hazard use different denominators. The requested primary estimand is the mean within-block R63-minus-K0 difference in even-minus-odd rates, distinct from the difference of pooled rates; own-corner subsets are separate populations. Such a split would not establish an output-position lock or a causal effect of delay.

Reproduction from repository root, with the historical saved files at the path specified in the task: `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/saved_return_lag_parity_20261030/precheck713.py` and `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/saved_return_lag_parity_20261030/controls713.py`. No ignored bulk was produced. No weights, gate credit, key bits or family exclusion follow.
