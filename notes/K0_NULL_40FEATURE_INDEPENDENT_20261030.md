# Independent 40-feature K0 calibration — step 353

**Pilot completed, but its required pre-pilot rehearsal was incomplete; main stopped at the predeclared time gate.** No Eye input was read or fitted, and no readable Eye plaintext appeared. There is no 100-replicate null verdict. The 32- and 64-group main AUC tables have **0/100 completed cells each**; their means, SDs, quantiles, rank references and bootstrap intervals were not computed. The old 0.6357421875 comparison would be **SUBSET-SPECIFIC**, not a reproduced 189-feature p-value or a test of an Eye family.

## Protocol and pilot

The frozen [protocol](../results/k0_null_40feature_independent_20261030/PROTOCOL.json) specifies exactly the ordered 15 P.lagbin, 8 P.autocorr, 5 T.pooled_cat, 8 S.recurrence_bin and 4 S.context3 features. The independent extractor implements the step 320 THEORY post-divergence offsets and right-closed lag bins, half-count autocorrelation, triple windows, post-opening recurrence and separate context opportunity/consistency conventions. It shares the completed 326 physical replay, source/key generator and learner, all pinned, but does not import its feature producer until after the independent pilot vectors are sealed. The source law and FA16 control are the inherited 271/320/326 laws; the second arm is positive, the five-penalty nested grouped logistic rule is unchanged, and no AUC reversal or single-null threshold was used. All optimizer results had to report success, stricter than accepting a failed optimizer with a small gradient.

Eight independent null replicates at namespace 353010000 + 1000r and one FA16 positive cohort at 353019000 each contain 64 balanced groups, with their first 32 balanced groups the paired n32 subset. Positive AUC is **1.000000 at n32 and 1.000000 at n64**. All 1,512 nested fitting cells converged, and the 1,152 pilot packets (1,183,104 characters) passed physical decode/re-encryption and the separate 40-feature counter. The independent arm uses trial + 9,000,000 for both source and key generation; actual source and key hashes differed in all 512 null groups. Hash equalities were diagnostic, not grounds for resampling. Positive-control sensitivity is conditional on the frozen synthetic prior and is not power against an unknown small mean bias.

The eight pilot null AUCs, descriptive only, are:

| Replicate | n32 | n64 |
|---:|---:|---:|
| 0 | 0.511719 | 0.464355 |
| 1 | 0.412109 | 0.464111 |
| 2 | 0.523438 | 0.623779 |
| 3 | 0.440430 | 0.401611 |
| 4 | 0.539062 | 0.362061 |
| 5 | 0.530273 | 0.452637 |
| 6 | 0.399414 | 0.398438 |
| 7 | 0.590820 | 0.542969 |

All nine cohorts were regenerated and their packets, vectors, fit statuses, predictions and AUCs matched exactly. At the forecast checkpoint, 9,519 seconds remained. Mean null-cohort production took 53.199 seconds and regeneration 51.769 seconds. A twofold projection of **main production alone** for 100 cohorts plus 1,200 seconds closeout is 11,840 seconds; including regeneration it is 22,194 seconds. Both exceed the remaining cap, so the explicit prerequisite forbids main sampling. The failure is a frozen time-budget rule, not an optimizer or positive-control failure. See [FORECAST.json](../results/k0_null_40feature_independent_20261030/FORECAST.json), per-cohort receipts and REBUILD.json.

## Checks and limits

Four full-shaped artificial fixtures agree with a separate straightforward counter and survive global label bijection; constant paired carriers give AUC .5. The serialized physical checks reject missing or duplicate groups, a changed feature, an altered key seed and a message-only relabelling; inner and outer folds keep group arms together, and fitted means use training rows. A 32-group physical route completed all 84 fits and reproduced its serialized packets, vectors, predictions and fits. Its first rebuild accidentally requested 64 groups, and the next exposed an aggregate fixture expecting both sizes; both errors were retained and corrected before pilot. The precheck does not establish a main result. It did not separately exercise every requested tampering scenario, including a rehashed altered source seed, and the complete main finalizer and report reconstruction were not rehearsed end to end; these remain open checks for a future attempt. The pilot was started before all required rehearsals were complete, so it is not a fully qualified prerequisite pass even though its measured controls and rebuild passed.

Only after [PILOT_VECTOR_SEAL.json](../results/k0_null_40feature_independent_20261030/PILOT_VECTOR_SEAL.json) did the comparison open completed 326 features.py: 3,456 integer values matched exactly and 42,624 floats matched bit-for-bit (zero differences over 1e-12, maximum absolute difference zero), with no discrepancy witnesses. These are pilot-packet comparisons, not checks on the ungenerated main. Whole-main seed replay, physical/count/fold/selection/AUC checks, producer comparison, bootstrap and report reconstruction are consequently **not run**. The small pilot cannot establish population equivalence or the requested null tail distribution.

The [dependency audit](../results/k0_null_40feature_independent_20261030/DEPENDENCY_AUDIT.json) records the committed 326 closure and all nine named public-book paths and matching hashes; the copied worker enforces its read-only factory/corpus allowlist and routes writes here. No historical packet, answer, private fixture or Eye input was used. Synthetic streams and rebuilds are ignored under generated/ and listed by size and SHA-256 in GENERATED_MANIFEST.json. One serial worker and numerical pools of one were used. Start 2026-10-29 23:00:07 UTC; forecast checkpoint 23:21:28 UTC; 3-hour cap and 20-minute closeout reserve.

For a fresh run, review the frozen protocol and execute `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_null_40feature_independent_20261030/pipeline.py pilot` in a clean task directory, after updating only its explicitly frozen deadline and output routing and rerunning the prechecks. Existing files must be preserved; this command cannot safely overwrite the sealed receipts. A new main requires a new predeclared budget or a separately validated faster implementation.
