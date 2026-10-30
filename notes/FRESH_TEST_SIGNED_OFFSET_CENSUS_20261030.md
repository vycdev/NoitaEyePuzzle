# Fresh test signed-offset census, step 458

The 4→5 collapse also appears in the independently recounted step 346 fresh test groups: K0 61→0, LF4 53→0, LF3 57→0, TB3 62→0, and TB3-S90 62→0 out of 64 each. FA16 and SR12 are already 0 at floor 4 and remain 0 at floor 5. This is a descriptive result for these saved synthetic groups, not a null-law conclusion, model ranking, threshold recommendation, or recovery result. No readable text appeared; no Eye input was accessed or fitted.

## Cohort and method

The manifest-pinned `test_jobs.json` was inspected before the carrier. Its fresh namespace has 64 jobs for each of K0, LF4, LF3, TB3, FA16, SR12 and TB3-S90. The eighth label, K0-independent, is the explicitly designated null arm and was excluded. Every selected family contains 32 English and 32 Finnish groups; complete `(family, trial, language)` identities are in `IDENTITIES.json`. Jobs SHA-256 is `fc0fee592077c373bfea0e58231420e701fc32782f8a347aee8b83394a913212`; carrier SHA-256 is `44775ce0546b9cd5da8ebfaa0fa361e378d1412e444bbc3fdb9a1db4c9ed3e25`. Both match the lane 2 manifest. Protocol, manifest, detector and other source pins are in `PINS.json`; lane 2 copies of the four requested documents match these local copies byte for byte.

Saved `H` is the shared discovery result from the canonical `scripts/marathon8b_detector_20261029.cjs`, as called by the step 346 worker and step 382 adapter. It uses earlier-message prefix cuts, maximal bijective windows, length ≥24, at most one-quarter literal equalities, and at least three repeated-symbol positions. We did not rediscover passages or independently establish that H is exhaustive or maximal. Every one of 13,038 used saved passages was independently checked for bounds, equal interval length, bijection, saved arrows and metadata, and the stated length/equality/strength filters. Fixed body order is lower index first; the signed offset is `other_start - start`. Each pair has a set of offsets, so repeated passages and duplicate offsets count once. The group statistic is the largest set size across all 36 pairs. A second reducer builds reversed edges and normalizes them back to the same orientation; it does not union both signs. They agree on every group. Sealed pair sets, including empty pairs, and all maximizing pair witnesses are in ignored `generated/sealed_results.jsonl`, hash recorded in `SEAL.json` and the bulk manifest.

For example, K0 trial 346250000 has maximizing pair 1,2 with offsets `[-34,-4,1,31]`; LF4 in that trial has a maximizing pair 1,2 with `[-34,31]`. The full witnesses and changed trial lists are reproducible from the sealed results and `TABLES.json`: the latter lists losses from 3→4 and 4→5 separately for every family/language. All 21 denominators are nonzero, so no rate is undefined.

## Floors and exact histograms

| Family / language | n | cardinality histogram | ≥3 | ≥4 | ≥5 |
|---|---:|---|---:|---:|---:|
| K0/en | 32 | {"1": 1, "4": 31} | 31/32 (96.9%) | 31/32 (96.9%) | 0/32 (0.0%) |
| K0/fi | 32 | {"1": 1, "3": 1, "4": 30} | 31/32 (96.9%) | 30/32 (93.8%) | 0/32 (0.0%) |
| K0/pooled | 64 | {"1": 2, "3": 1, "4": 61} | 62/64 (96.9%) | 61/64 (95.3%) | 0/64 (0.0%) |
| LF4/en | 32 | {"2": 3, "3": 1, "4": 28} | 29/32 (90.6%) | 28/32 (87.5%) | 0/32 (0.0%) |
| LF4/fi | 32 | {"0": 1, "1": 3, "2": 1, "3": 2, "4": 25} | 27/32 (84.4%) | 25/32 (78.1%) | 0/32 (0.0%) |
| LF4/pooled | 64 | {"0": 1, "1": 3, "2": 4, "3": 3, "4": 53} | 56/64 (87.5%) | 53/64 (82.8%) | 0/64 (0.0%) |
| LF3/en | 32 | {"1": 1, "2": 3, "4": 28} | 28/32 (87.5%) | 28/32 (87.5%) | 0/32 (0.0%) |
| LF3/fi | 32 | {"1": 1, "2": 2, "4": 29} | 29/32 (90.6%) | 29/32 (90.6%) | 0/32 (0.0%) |
| LF3/pooled | 64 | {"1": 2, "2": 5, "4": 57} | 57/64 (89.1%) | 57/64 (89.1%) | 0/64 (0.0%) |
| TB3/en | 32 | {"4": 32} | 32/32 (100.0%) | 32/32 (100.0%) | 0/32 (0.0%) |
| TB3/fi | 32 | {"1": 1, "2": 1, "4": 30} | 30/32 (93.8%) | 30/32 (93.8%) | 0/32 (0.0%) |
| TB3/pooled | 64 | {"1": 1, "2": 1, "4": 62} | 62/64 (96.9%) | 62/64 (96.9%) | 0/64 (0.0%) |
| FA16/en | 32 | {"0": 31, "1": 1} | 0/32 (0.0%) | 0/32 (0.0%) | 0/32 (0.0%) |
| FA16/fi | 32 | {"0": 32} | 0/32 (0.0%) | 0/32 (0.0%) | 0/32 (0.0%) |
| FA16/pooled | 64 | {"0": 63, "1": 1} | 0/64 (0.0%) | 0/64 (0.0%) | 0/64 (0.0%) |
| SR12/en | 32 | {"0": 32} | 0/32 (0.0%) | 0/32 (0.0%) | 0/32 (0.0%) |
| SR12/fi | 32 | {"0": 32} | 0/32 (0.0%) | 0/32 (0.0%) | 0/32 (0.0%) |
| SR12/pooled | 64 | {"0": 64} | 0/64 (0.0%) | 0/64 (0.0%) | 0/64 (0.0%) |
| TB3-S90/en | 32 | {"4": 32} | 32/32 (100.0%) | 32/32 (100.0%) | 0/32 (0.0%) |
| TB3-S90/fi | 32 | {"1": 1, "2": 1, "4": 30} | 30/32 (93.8%) | 30/32 (93.8%) | 0/32 (0.0%) |
| TB3-S90/pooled | 64 | {"1": 1, "2": 1, "4": 62} | 62/64 (96.9%) | 62/64 (96.9%) | 0/64 (0.0%) |

Step 382's claim concerned its exposed step 305 K0/LF4 cohort and its matched, feasibility-conditioned nulls. This fresh step 346 test cohort is different; the replication above concerns the offset floor only and does not imply transfer of the earlier joint-floor or null statements. No authenticated top-level saved maximum-offset field exists in the 448 selected packet schemas, so there was no corresponding saved value to compare; no classifier or score outputs were read. This is an unavailable comparison, not agreement or discrepancy.

## Controls, pilot, seal and reconstruction

The serialized fixture route covered empty H, negative/zero/positive offsets, duplicate passages and repeated offsets, multiple pairs, reverse orientation, and physically realized maxima 3, 4 and 5; the 4→5 fixture changes the floor-5 decision. Exhaustion checked 16,084 short binary-sequence intervals against an equality-pattern brute oracle. Coordinate, signed-offset and identity/map corruption was rejected; rehashed-style count, family, missing, duplicate and report changes were rejected by comparing reconstructed semantics. The fixture export, table and report were rebuilt after serialization. These controls check the coordinate and reduction instrument; they do not independently validate the shared detector's maximality.

There was an initial 14-group exploratory pilot before the final freeze, after an initial control correction. It exposed those same groups, and led only to explicitly recording empty pair sets and zero-max witnesses; the selection and floor rule did not change. Controls were rerun, code and rules frozen in `FREEZE.json`, and the 14-group pilot repeated. That repeated pilot is therefore not fresh: it validates the instrument and runtime, not a holdout claim. It covered one English and one Finnish group per family, with exact reducer and report reconstruction agreement. Its 1.463 seconds yields a conservative twice-full extrapolation plus 1,200-second delivery reserve of 1,293.6 seconds against 10,800 seconds. Main processing sealed all 448 results before checking the carrier schema for saved comparison fields. The independent post-seal audit re-exported the five allowed fields into an empty destination, revalidated all passages with a separate implementation, reconstructed every set, witness, floor, histogram, changed-ID list and table, and matched the seal and numerical table exactly. It does not make discovery independent.

Start 2026-10-30 03:36:54 UTC; formal control checkpoint 03:38:17, pilot 03:38:24, main seal 03:38:32, rebuild 03:38:38 UTC. Stage timestamps and monotonic clock are in `CLOCK.jsonl`; the first control attempt failed a JSON integer-key round-trip and was corrected before the repeated controls. This run used one process at a time and no new sources or keys. The formal run finished well inside the three-hour cap. All artificial fixtures use namespace 458000000+.

Rebuild from repository root, with lane 2's two pinned ignored files available:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python -B results/fresh_test_signed_offset_census_20261030/census458.py controls
/Users/vycdev/eyeloop/venv/bin/python -B results/fresh_test_signed_offset_census_20261030/census458.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/fresh_test_signed_offset_census_20261030/census458.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/fresh_test_signed_offset_census_20261030/census458.py rebuild
/Users/vycdev/eyeloop/venv/bin/python -B results/fresh_test_signed_offset_census_20261030/audit458.py
```

These commands overwrite task-owned generated artifacts and receipts; preserve the delivered seal first if retaining this run's timestamps is necessary. `GENERATED_MANIFEST.json` records ignored bulk sizes and hashes. There was no classifier rerun, actual-key recovery, source factory, or new cohort.
