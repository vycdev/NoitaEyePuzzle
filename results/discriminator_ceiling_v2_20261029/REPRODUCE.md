# Step326 reproduction

The delivered run has complete NOISE calibration and a partial main. Unchanged
optimizer caps prevent complete null and multinomial fitting. No Eye input was
read or hashed. FINAL_SEAL.json is a NOT_SEALED status receipt; **do not call the
prepared seal_final_v2.py or finalizer_v2.py on this incomplete run**.

Use Python3.12 at `/Users/vycdev/eyeloop/venv/bin/python`, NumPy/SciPy and Node.
No installation or fetch is needed. The code forces every numerical pool and
Node pool to one thread. Run one controller at a time. All generated streams,
models, logs and caches belong under this task's ignored `generated/` directory.

The delivered receipts are immutable: output creation is exclusive. For a fresh
replay, copy the `.py` and `.cjs` sources and the unchanged `FEATURE_SEAL.json`,
`INPUTS.json`, `ACCESS.json`, and `THEORY.md` to a new task directory directly
under `results/`. Create `generated/tmp` and `generated/cache`. Write a new
START.json containing the current UTC `start_utc`, `time.monotonic()` as
`start_monotonic_estimate`, and `cap_seconds:12600`. This is a regeneration,
not permission to replace or reinterpret the delivered receipts.

All foreign paths in ACCESS/INPUTS/INPUT_CLOSURE are exact read-only public
factory/corpus paths in lane1. The original step320 feature seal stays
byte-identical, including its historical absolute pins. Verify the complete
INPUT_CLOSURE before fresh draws; it closes the previously declared lazy
marathon7 dependency without changing any feature or factory. Never search
scratch or read private fixtures/historical answers.

Set `PYTHONDONTWRITEBYTECODE=1` for every invocation. In the fresh output copy:

```sh
PY=/Users/vycdev/eyeloop/venv/bin/python
$PY study.py pilot
$PY replay_check_v2.py
# Any unequal AUC or packet hash is REPLAY FAIL; stop all following stages.
$PY v2.py diagnosis
$PY launch_v2.py stage2_v2.py
# Continue only when PROTOCOL_V2.json instrument_valid is true.
$PY launch_v2.py main_v2.py main_run
# Expected RuntimeError in S-only ablation; retain failed controller output.
$PY numerical_audit_v2.py
$PY operational_rehearsal_v2.py
$PY resume_main_v2.py main_run
# Expected RuntimeError in out multinomial/.01/fold0 (400-iteration cap).
$PY training_inventory_v2.py
$PY null_path_audit_v2.py
# Records first null replicate failure without removing any grid point.
$PY partial_test_v2.py
$PY report_blocked_v2.py
# Only after every generated log writer exits:
$PY manifest_v2.py
```

Invoke scripts by absolute path or repository-relative path from the repository
root, as in the delivered controller logs. They derive their own output directory
from `__file__`. The shorthand commands above name the corresponding files.
The launcher attempts nice+10 for its own controller only, records the result,
sets repository-local cache/temp paths, and executes the target in-process.

Replay uses namespace320000000 and all32 balanced groups/all8 arms. Stage1 uses
500 seeded within-group swaps, then40 independent null replicates at32 groups,
40 at64,40 same-source/fresh-key and40 fresh-source/same-key replicates at32.
DIAGNOSIS_PLAN records exact bases and increments. Every permutation reruns the
full nested CV selection pipeline. Both learners/both sets retain fixed direction.

Stage2 freezes the diagnosis-dependent control rule and rehearses4 training
groups,4 test groups, serialization, null-rank/Holm calibration, every verdict
branch, exclusive second-read rejection, and9 omissions. The v2 primary
persistent-pair feature set remains out-of-card logistic; all-block logistic
remains the primary control instrument. All other learners/blocks are descriptive.
The successful rehearsal uses four English training groups so all four frozen
folds are populated; its test set is balanced. REHEARSAL_FIX preserves the initial
balanced-dummy empty-fold failure, which preceded any main draw or protocol seal.
To regenerate that optional failed fixture in a fresh copy, import `v2.generate`,
`common.balanced`, `common.ARMS`, `main_v2.add_omissions` and `train_bundle`;
call `generate('dummy_train', [{'id':a,'trial':t} for t in balanced(326250000,4)
for a in ARMS+['K0-independent']])`, then
`train_bundle(add_omissions('dummy_train'))`. The unchanged kNN predict raises
IndexError on an empty fold. Do not change the learner or use that fixture as
scientific evidence. The failed fixture is included in the delivered manifest.

Stage3 training/test namespaces are326100000/326200000 (128/64 balanced groups).
The size-matched null plan starts326300000 with127 independent replicates: replicate
r trains on balanced(base+r*1000,128) and tests on balanced(base+r*1000+500,64).
This count gives minimum empirical p1/128, sufficient resolution for Holm6 at.05.
No test fold chooses preprocessing, regularization, neighbours or temperature.
Group bootstrap seed326500000 has2000 replicates. Quantiles use NumPy linear
interpolation. Rank p is `(1+count(null_AUC >= observed_AUC))/(N+1)`.
The delivered size-matched null stops at replicate0, out logistic/.01/fold1:
300 iterations, gradient .001530388 > .001. The Stage1 nested64 null cannot
replace it. Pairwise training attempts264 fits, retaining237 converged models
and27 explicit failures. Multinomial out/.01/fold0 fails at400 iterations with
gradient .202167471. Numerical options, grids and learners are unchanged.

The training-only operational continuation records failed cells and attempts
the rest. Its successful dummy model weights and CV results match the original
exactly. No failed iterate, changed solver, shortened grid or alternate model
is accepted. Its initial conservative test-generation stop is relaxed only for
partial reporting: partial_test_v2 seals all successful models and every failure
before the fixed test draw. It cannot complete main or authorize Eye access.
All237 estimable held-out AUCs have independent rank checks. Future optimizer
repairs require fresh cohorts; this exposed partial test is not fresh validation.

Models, packets and feature arrays can be regenerated and checked against
GENERATED_MANIFEST. JSON AUCs and deterministic streams reproduce exactly in
the pinned environment; timestamp-bearing logs/receipts naturally have new hashes.
The prepared Eye open/read branch is in finalizer_v2.consume_once; it was never
executed on Eye input. Synthetic rehearsals exercise it only on generated
stand-ins. No Eye raw input is copied into generated storage, and there are no
Eye probabilities, ranks or omission spreads. This is no recovery-gate credit.
