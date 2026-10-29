# Independent cyclic-label bank rebuild — step 278, 2026-10-29

The independent synthetic rebuild reproduces the published finite census: **224 packets, 6,575 runs, 190,335 run-ticks**, 2,849 visited-arrow survivors and 788 fixed-entry-bank survivors. After the independent stream was closed, a comparison of 2,015,125 scientific field values found no differences, missing runs or extra runs. No Eye input was read or fitted and no readable Eye plaintext appeared. This is an informed, exposed saved-cohort check, not a blind or fresh-population study.

## Scope, pins and clock

The selected first 32 per language of S01, S02 and CH8 main and first 16 per language of CH9 pilot are the exact 224 identities in the predecessor selector. All three original packet byte counts and SHA-256s and all 44 public closure file hashes matched before importing the pure factories. The nine pinned public source books were checked against the source protocol. The exact read allowlist, all hashes, selector, owned paths, code and controls are recorded in [FREEZE.json](../results/cyclic_bank_independent_rebuild_20261029/FREEZE.json). Factories were reused; state transition, physical forward/inverse simulation, interval enumeration, covariance, aggregation and validator were newly written. No predecessor census, tracer, validator, scorer or 216/232 driver was imported or run. The post-seal comparison replays the new physical implementation to derive witnesses not stored in the first stream.

UTC start was 19:45:02; the production pilot and independent validation finished by 19:48:25; freeze preceded the full start at 19:48:36; full validation/seal completed by 19:49:23; comparison finished by 19:50:21. The timed pilot cost 6.445 seconds end to end, yielding the prescribed forecast of 1,770.7 seconds including 25 minutes for delivery, below the three-hour limit. The pilot used a monotonic timer; the initial start was recorded in UTC only, so an independent monotonic total-awake measurement was not retained. The stated Mac environment does not sleep. This is a clock-recording limitation rather than a claim of exact measured total awake seconds.

For each body the cut is its maximum shared plaintext prefix with any other body; all maximal aligned equal-plaintext intervals of length at least 24 after both cuts are enumerated without output filtering. The fixed map is `f(x)=L[(invL(x)+d) mod 83]`, `d=(z_right-z_left) mod 83`, and `f(-1)=-1`. Raw order, omitted previous-face compatibility, ordered punctured bank and visited output arrows are separate, potentially overlapping predicates. Instantaneous maps use each tick's delta. Context is queue equality for S01, always true for S02, last equality for CH8, and last-and-second equality for CH9. S02's effective phase is `h+token`, CH9's is `h+7*last+11*second`. Suffix indices are relative to each interval; starts and offsets are absolute body coordinates. A null suffix is censored at interval end.

## Census and comparisons

| Mechanism/language/stage | Packets | Runs | Ticks | Visited | Fixed bank | Visited only | Context with bank failure | Each suffix exists |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 EN main | 32 | 921 | 26,926 | 78 | 6 | 72 | 420 | 892 |
| S01 FI main | 32 | 985 | 28,535 | 96 | 4 | 92 | 469 | 973 |
| S02 EN main | 32 | 921 | 26,926 | 797 | 435 | 362 | 486 | 921 |
| S02 FI main | 32 | 985 | 28,535 | 804 | 343 | 461 | 642 | 985 |
| CH8 EN main | 32 | 879 | 24,989 | 402 | 0 | 402 | 472 | 879 |
| CH8 FI main | 32 | 990 | 28,698 | 456 | 0 | 456 | 563 | 990 |
| CH9 EN pilot | 16 | 443 | 12,939 | 108 | 0 | 108 | 199 | 443 |
| CH9 FI pilot | 16 | 451 | 12,787 | 108 | 0 | 108 | 287 | 451 |

Each suffix-existence total is 6,534/6,575, but context and instantaneous-raw starts differ on 897 runs and instantaneous-raw and newly fixed-bank starts on 3,947. S02 token and phase equality occur on 621 and 578 of 55,461 ticks, respectively. The specific obstruction `context && instantaneous raw && !instantaneous omission && !instantaneous bank` occurs on 3,538 runs and agrees field-for-field with the predecessor. The broader independent aggregate `contextOmissionFailure`, which does not require raw covariance or bank failure, is 6,432; it measures a different predicate and is not a discrepancy in the historical obstruction. [AGGREGATE.json](../results/cyclic_bank_independent_rebuild_20261029/AGGREGATE.json) preserves the broader count explicitly.

The independent writer closed a 28,655,898-byte stream, SHA-256 `aa57a5cd933e65ebe24ec1a0c59983172219560d897522d671235dbff0874923`, before any historical numeric export read. Lane 8's ignored historical full stream was absent; the exact finished copy in lane 13 matched the historical seal `41a7a8c49a8f637385c0a84819a562421a5277f8cdbc6d9d07eef335861003d6`. The comparison reconstructed cuts, per-tick delta, first conflict witnesses and obstruction from the independent physical histories. All 6,575 stable packet/pair/offset/start/length identities and every historical run and tick field compared match; zero missing, extra or different fields. Full difference output is empty and its receipt is [COMPARISON.json](../results/cyclic_bank_independent_rebuild_20261029/COMPARISON.json). This does not change step 216's premature-seal failure or step 232's position-correspondence failure, nor step 255's recorded development qualifications.

## Preparation and limitations

The pilot contained 16 packets, 519 intervals and 14,543 ticks; both interval enumerators agreed and independent direct physical replay and predicates checked every tick. A preparation bug in the validator's alignment indexing was corrected before the controlling pilot and freeze. Namespace 278000000 controls found preserving, breaking, visited-only and context-with-bank-failure legal fixtures for all four mechanisms. For example S01 trial 14 has entry delta 21, no arrow conflict and a bank failure at relative index 0; CH9 trial 1 has delta 13, first arrow conflict 10 and first bank failure 1. Small cyclic inverse/orientation and boundary, empty and clipping checks, previous-face puncturing, noncyclic correspondence, unequal suffix starts and mutated phase, face, queue, raw, bank, previous face and CH8 chart were exercised. The independent validator separately rebuilt all 230,048 physical characters, interval identities, tick predicates and suffix quantifiers for the full stream.

The preparation tested missing, duplicate, truncated and scientifically altered rows with a freshly computed hash, aggregation, comparator complete/discrepancy responses and an actual child exiting 7. The incomplete comparator path was exercised after the seal. There is no separate worker supervisor in this serial exporter, so the exiting-child test does **not** establish that the exporter detects a failing worker; nor did the preparation exercise a hashed-footer finalizer, because this stream uses a closed-file hash and independent validator instead. These are narrower pipeline controls than requested and than step 255's preparation. The post-seal comparison adapter and its witness derivation were written after exposure; the sealed scientific tick and suffix results were not changed. The all-field agreement is therefore an informed replay, not an independently frozen historical-comparison adapter.

This finite, selected synthetic result supplies no convergence theorem, six-floor guarantee, p-value, family exclusion, Eye key bits, recovery-gate credit or new cipher SIGNAL. Source/key priors and exposed aggregates limit interpretation. The gate remains 98% plus proved equivalence.

## Regeneration

From the repository root, with pinned lane2/lane3 factories, the nine books and the authenticated lane13 historical copy available, one worker and numeric pools set to one:

```sh
export UV_THREADPOOL_SIZE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
node results/cyclic_bank_independent_rebuild_20261029/rebuild.cjs pilot
node results/cyclic_bank_independent_rebuild_20261029/controls.cjs
node results/cyclic_bank_independent_rebuild_20261029/rebuild.cjs full
node results/cyclic_bank_independent_rebuild_20261029/aggregate.cjs results/cyclic_bank_independent_rebuild_20261029/generated/full.jsonl
node results/cyclic_bank_independent_rebuild_20261029/postseal_compare.cjs
```

The bulk stream and controls remain ignored; [GENERATED_MANIFEST.json](../results/cyclic_bank_independent_rebuild_20261029/GENERATED_MANIFEST.json) records their sizes and hashes. Regeneration overwrites the owned ignored output; preserve the recorded seal and compare results before interpreting a replay.
