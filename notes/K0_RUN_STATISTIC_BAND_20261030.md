# K0 run-statistic reference band — step 557

**K0_13RUN_RARE** under the requested descriptive rule: 1/384 groups (0.2604%) have Lmax ≥ 13, with a 95% Clopper–Pearson interval of 0.0066%–1.4423%. The Eye's Lmax 13 exceeds the empirical central 95% band's upper endpoint 7. No readable text appeared or was sought. This is a reference for this fixed synthetic source and key law, not a cipher exclusion, scoreboard change, recovery-gate credit, or Eye fit.

Definitions: for each of the 36 unordered pairs of nine bodies, find the first ciphertext mismatch d after a strictly positive common prefix; pairs with no positive prefix or no mismatch have no eligible return window. Examine equality at positions d+1 through d+64, censored by the shorter body. Maximal consecutive equality runs are confined to that pair and window; unavailable positions break runs. Lmax is the longest run, N4 and N8 count maximal runs of length at least 4 and 8, and RF is the number of equal positions in runs of length at least 2 divided by all equal return positions, undefined when no returns. Deletion removes the E1/W1 *pair*, not both bodies. This follows [step 526](EYE_RUNS_SHAPE_CACHE_INDEPENDENT_RECOUNT_20261030.md) and [run discriminator](RETURN_RUN_DISCRIMINATOR_20261029.md). The joint threshold is RF ≥ 26/83, not 26 return positions. The independently written counter does not import producer code.

The authenticated step 487 projection, SHA-256 `f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d`, produces the expected full 13/2/1/26-of-83 and pair-deleted 3/0/0/9-of-64. The fixed controls, with expected values recorded in advance, pass: a prefix/mismatch toy with five consecutive and one isolated return gives 5/1/0/5-of-6; all-distinct and two identical bodies have no eligible post-mismatch returns. No fix was needed. [Eye receipt](../results/k0_run_statistic_band_20261030/EYE_CONTROL.json), [controls](../results/k0_run_statistic_band_20261030/CONTROLS.json).

The saved [step 515](K0_NAT_ALL_BOOKS_TRANSFER_COMPLETED_20261030.md) raw stream already contains ciphertext in `S`; its SHA-256 is `98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5`, agreeing with [step 540](K0_ALL_BOOK_REFERENCE_INDEPENDENT_RECOUNT_V2_20261030.md), which independently replayed all 384 groups. No regeneration or floor adapter is used. The ciphertext order follows the Eye-shaped nine-body framing; body lengths match the authenticated projection in order, and positions 0/1 are the E1/W1-role pair. This role assignment follows the positional framing and is not a separately embedded identity label. All 13,824 full pair windows are eligible. Groups are 192 EN and 192 FI, from nine repeatedly reused books.

All triples below are empirical nearest-rank 2.5%, 50%, 97.5% quantiles; RF is a fraction. No RF values are undefined.

| Reading | Lmax | N4 | N8 | RF |
|---|---|---|---|---|
| Full, 384 | 2 / 3 / 7 | 0 / 0 / 3 | 0 / 0 / 0 | .0274 / .2034 / .4768 |
| Drop pair, 384 | 2 / 3 / 7 | 0 / 0 / 3 | 0 / 0 / 0 | .0202 / .2018 / .4752 |
| EN full, 192 | 2 / 3 / 7 | 0 / 0 / 3 | 0 / 0 / 0 | .0274 / .1981 / .4897 |
| FI full, 192 | 2 / 3 / 8 | 0 / 0 / 3 | 0 / 0 / 1 | .0274 / .2093 / .4768 |

The joint event Lmax ≥ 13 and RF ≥ 26/83 occurs in **0/384**. EN has 0/192 run13 groups and FI has 1/192; language and deleted-pair intervals and quantiles are in [SUMMARY.json](../results/k0_run_statistic_band_20261030/SUMMARY.json). The sole qualifying group is FI trial 515100216: 15/1/1/24-of-88 (RF .2727); after deletion it remains 15/1/1/24-of-86 (RF .2791). Thus its conditional profile is one observation, not a stable distribution. The deleted-pair run13 rate is also 1/384; its joint count is 0/384.

For comparison with step 515, consecutive groups form 48 eight-group cohorts and 24 paired sixteen-group unions; calculate the median of each statistic within each block and nearest-rank quantiles across blocks. Full 8-group median bands are Lmax 2.5/3/4, N4 0/0/1, N8 0/0/0, RF .1289/.2035/.3086. Full 16-group bands are 2.5/3/4, 0/0/1, 0/0/0, .1340/.2017/.2667. Deleted-pair bands are in the summary. These describe distributions of cohort medians, not new Eye observations or independent samples.

The exact binomial interval is descriptive: the allocation fixes language and book quotas, reuses source books and shares the generator law, so independent identically distributed sampling and future coverage are not established. The sample does not estimate all K0 source priors. Nearest-rank quantiles and inclusive comparisons are explicit; no significance or multiple-testing claim is made.

Start 2026-10-30 07:04:28 UTC; controls checkpoint 07:05:26, main completed 07:05:35, empty-directory rebuild 07:05:54. The rebuild independently reran this counter on the same authenticated stream and compared JSON after round-trip and sorted dumps; both rows and summary matched. [Rebuild](../results/k0_run_statistic_band_20261030/REBUILD.json), [code](../results/k0_run_statistic_band_20261030/run557.py). One worker was used. No synthetic stream was copied to the repository; bulk rows remain ignored.

NEXT: Replicate the fixed run-statistic analysis on a freshly generated K0 source allocation with held-out public books and the same pair deletion, without Eye fitting.
