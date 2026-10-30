# DICE24 versus protected-null book leverage — step 636

No readable text appeared or was sought. This is a descriptive census of the exposed step 616 main cohort, not fresh confirmation or an Eye fit. The original interrupted-pilot and late-fixture chronology remains qualified as detailed in [step 616](DICE24_FIVE_SIX_FLOOR_FRESH_20261030.md).

## Population and estimands

The authenticated main jobs contain 128 matched blocks, 64 English and 64 Finnish, with all four arms per block. The 16-block pilot and interrupted pilot were excluded. All nine books, packet lengths, source hashes and pairings agree with the pinned jobs, source metadata and dependency closure; [authentication receipt](../results/dice24_book_leverage_census_20261030/AUTH.json) records the input sizes and hashes. Book IDs follow the authenticated source book list indexed by the source trial, independently checked against packet metadata. No carrier failed; no C5 input was undefined, so the completion bounds equal the reported differences.

For block i, dᵢ = C5(DICE24) − C5(own null). The retained-block mixture is Σdᵢ/N. The language-half equal-book estimate is ½Σₗ(1/Bₗ)Σᵦ(Σᵢ∈ᵦdᵢ/nᵦ), with Bₗ the number of retained books in language l. A block in book b therefore has weight 1/(2Bₗnᵦ). After each deletion, both N and the affected Bₗ and nᵦ are recomputed; a missing language or zero denominator is undefined. Full weights are 1/(6nᵦ) for English and 1/(12nᵦ) for Finnish. These are descriptive contrasts, not inferred family weights.

C5 requires at least 18 passages, 13 extras, 69 closures, 119 noncommutations, triangle support 25 with zero conflicts, S2 between 45 and 95, actual early occupancy at most 6/144 and next-bin occupancy at least 8/144. UNKNOWN fails. Offset and C6 are descriptive; the serialized rows retain both.

## Paired outcomes

Counts are 00 / 01 / 10 / 11 for first arm / second arm. Differences and intervals are proportions.

| Comparison | Scope | Blocks | 00 / 01 / 10 / 11 | Mixture | 95% interval |
|---|---|---:|---|---:|---|
| DICE24 − own null | pooled | 128 | 102/3/22/1 | +0.148438 | [+0.078125, +0.218750] |
| DICE24 − own null | en | 64 | 52/2/10/0 | +0.125000 | [+0.031250, +0.234375] |
| DICE24 − own null | fi | 64 | 50/1/12/1 | +0.171875 | [+0.078125, +0.265625] |
| K0 − own null | pooled | 128 | 120/3/5/0 | +0.015625 | [-0.023438, +0.054688] |
| K0 − own null | en | 64 | 58/2/4/0 | +0.031250 | [-0.046875, +0.109375] |
| K0 − own null | fi | 64 | 62/1/1/0 | +0.000000 | [-0.046875, +0.046875] |
| DICE24 − K0 | pooled | 128 | 101/4/22/1 | +0.140625 | [+0.070312, +0.210938] |
| DICE24 − K0 | en | 64 | 51/3/9/1 | +0.093750 | [-0.015625, +0.203125] |
| DICE24 − K0 | fi | 64 | 50/1/13/0 | +0.187500 | [+0.093750, +0.296875] |

The primary equal-book estimate is +0.145743, interval [+0.076118, +0.216883]. Secondary equal-book estimates are +0.015512 for K0 versus its null and +0.139322 for DICE24 versus K0. The full detailed [tables](../results/dice24_book_leverage_census_20261030/TABLES.json) include the secondary book deletions and both interval types.

## Book contributions and deletions

Net is the number of 10 blocks minus 01 blocks in that book. Change is deletion estimate minus its own full-population estimate.

| Book | Language | n | Net | Book difference | Mixture after deletion | Change | Equal-book after deletion | Change |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 11940 | fi | 10 | +0 | +0.000000 | +0.161017 | +0.012579 | +0.162410 | +0.016667 |
| 1342 | en | 21 | +3 | +0.142857 | +0.149533 | +0.001095 | +0.141234 | -0.004509 |
| 13691 | fi | 10 | +0 | +0.000000 | +0.161017 | +0.012579 | +0.162410 | +0.016667 |
| 13920 | fi | 11 | +3 | +0.272727 | +0.136752 | -0.011685 | +0.135137 | -0.010606 |
| 1400 | en | 22 | +3 | +0.136364 | +0.150943 | +0.002506 | +0.142857 | -0.002886 |
| 36190 | fi | 11 | +4 | +0.363636 | +0.128205 | -0.020232 | +0.126046 | -0.019697 |
| 45046 | fi | 11 | +2 | +0.181818 | +0.145299 | -0.003138 | +0.144228 | -0.001515 |
| 5186 | en | 21 | +2 | +0.095238 | +0.158879 | +0.010441 | +0.153139 | +0.007395 |
| 7000 | fi | 11 | +2 | +0.181818 | +0.145299 | -0.003138 | +0.144228 | -0.001515 |

Across all nine deletions, retained-mixture differences range from +0.128205 to +0.161017; equal-book differences range from +0.126046 to +0.162410. No primary sign reversal occurs. The paired contrasts are not nine confirmation tests.

## Checks and limits

The four-block balanced pilot took 11.25 seconds; its conservative forecast was 2242.4 seconds including twice the census, eight-block validation, bootstrap/rebuild allowance and 1,200 seconds for delivery. The separately enumerated book-only shift has pooled 0.5 and equal-book 0.25 and becomes zero when its book is deleted. Wrong pairing, book ID, conditional denominator, deletion normalization and weight normalization were each exercised as actual wrong reducers and detected; reversal, unequal book sizes, both signs, missing arms and zero denominators were exercised. [Controls](../results/dice24_book_leverage_census_20261030/CONTROLS.json) record the one pre-pilot harness correction: the old archive contained no C5 corners, so exposed saved main corner and noncorner packets were added. Physical archived packets flowed through independent counters and the production table writer before pilot.

Qualification for this step: the pre-pilot success, missing-arm and empty fixtures were serialized through a fixture-specific JSON/Markdown writer, rather than the same final report writer. The actual report writer was subsequently exercised on all three cases after the pilot; that post-pilot check does not repair the chronology. This is an exposed-cohort descriptive result, not a fresh confirmation.

Every carrier was independently recounted from its physical sequence and canonical passages, and a second raw-lag route agreed on every carrier. All saved corner decisions agreed with the independent recount. A second exact-rational route checked identities, book contributions, both weights and every deletion for all three contrasts. Eight balanced main blocks were regenerated from original seeds into empty task-owned storage: all 32 packets matched, passages were independently rediscovered, originals physically replayed, and null prefix, histogram, no-double and protected-block constraints checked. A clean rebuild from serialized rows reproduced every numerical table and generated Markdown. See [validation](../results/dice24_book_leverage_census_20261030/VALIDATION.json).

For each comparison, 5,000 fixed-seed resamples draw whole four-arm blocks within each book, preserving book quotas and pairing; percentile intervals are pointwise, descriptive and not simultaneous. The declared weighting is recomputed from the fixed retained book quotas. No resample was undefined. The protected null uses 2,048 feasibility-conditioned proposals and a 100,000-attempt residual cap per body; mixing and uniformity are unproved. Reused books and the synthetic source/prototype law preclude an unseen-book population claim. Language, alphabet and prototypes are confounded; the differences do not establish a causal book effect. No Eye probability, source exclusion, key bits, recovery credit or new cipher signal follows.

Start 2026-10-30 09:51:14 UTC; the owner describes this host as never sleeping, so elapsed UTC is charged as awake. One worker and one numerical thread were used. Task-only generated artifacts and their pins are listed in [manifest](../results/dice24_book_leverage_census_20261030/GENERATED_MANIFEST.json); commands and replay details are in [reproduction](../results/dice24_book_leverage_census_20261030/REPRODUCE.md).

NEXT: Independently repeat the frozen DICE24-versus-own-null corner contrast on fresh source and book allocations with all production-writer fixtures completed before the first pilot.
