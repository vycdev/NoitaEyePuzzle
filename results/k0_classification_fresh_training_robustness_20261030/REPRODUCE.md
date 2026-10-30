# Step384 reproduction

Use `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12, NumPy, SciPy) and Node.
No downloads or installs are needed. One computational worker; all numerical,
libuv and V8 pools are one. No raw Eye input is authorized. The only Eye-derived
input is346's explicitly named EYE_READ.json `full.features`; the old serialized
model is used only for the saved-vector equivalence control. Never run the old
drivers or consumable finalizer.

All output paths must be inside this task's owned directory. Delivered receipts
use exclusive creation; retain them and use a new owned `generated/replay_NAME`
directory for regeneration. `INPUT_PINS.json` provides the exact source, factory,
protocol, cache and executable dependency hashes, including the completed lane2
inputs and public books in lane1. No other clone is written. The worker enforces
its inherited explicit read-only allowlist and local-only writes.

Initialization and controls, in the original delivery order:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/initialize.py
/Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/controls.py
# The first artificial one-feature shift failed sensitivity. Before any scientific
# draws, controls.py was revised to a deliberately large all-feature shift.
mkdir results/k0_classification_fresh_training_robustness_20261030/generated/controls_retry
K0_OUTPUT_DIR="$PWD/results/k0_classification_fresh_training_robustness_20261030/generated/controls_retry" /Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/controls.py
/Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/freeze.py
```

The retained controls.py is the final passing fixture. Do not repeat the initial
failed fixture as scientific evidence. Artificial control sensitivity is not a
power guarantee for small physical differences.

To reconstruct a complete cohort from public source/key seeds into an empty
owned directory (do not reuse an existing destination):

```sh
mkdir results/k0_classification_fresh_training_robustness_20261030/generated/replay_pilot
K0_OUTPUT_DIR="$PWD/results/k0_classification_fresh_training_robustness_20261030/generated/replay_pilot" /Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/run_cohort.py pilot 384010000 384015000 384016000
/Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/compare_reconstruction.py results/k0_classification_fresh_training_robustness_20261030/generated/pilot results/k0_classification_fresh_training_robustness_20261030/generated/replay_pilot
```

The controller requires the immutable START clock to remain inside its four-hour
budget. For a later independent reproduction, copy source/compact receipts into
a new task-owned directory, initialize a fresh START there (same cap/reserve),
then repin that new namespace in CODE_FREEZE before generating anything. Exact
scientific files and selectors must be unchanged. Path/clock-bearing receipts
naturally differ. Old source pins must remain verified; do not silently update
scientific inputs after a mismatch.

Original delivery uses `generated/pilot_reconstruction`, then:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/pilot_gate.py
# Only if PILOT_GATE is PASS and MAIN_SELECTORS_FROZEN exists:
/Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/run_main.py
/Users/vycdev/eyeloop/venv/bin/python -B results/k0_classification_fresh_training_robustness_20261030/final_audit.py
```

`run_main.py` runs exactly c0/c1/c2, each followed by full empty-directory
regeneration, sequentially. Training bases are384100000+10000*c, test bases
384105000+10000*c, bootstrap bases384200000+10000*c. Training/test groups are128/64,
each balanced by the original modulo-nine language rule. The inherited worker
retains EDIT_NAMESPACE271000000, independent-arm offset9000000, all factory
namespaces, source rejection/conditioning rules and paired keys/sources.
Train/test disjointness is checked from actual source/key hashes as well as group
IDs. The bootstrap uses2000 language-stratified paired group resamples.

Every call to the unchanged Newton solver is independently checked against the
original summed objective and row-wise probability-form gradient at<=1e-8.
Expected numerical calls per cohort:4662, including220 binary grids/final fits
and42 seven-arm softmax CV/final fits. All264 final pair models include the44
unchanged rank-kNN companions. Serialized model predictions are compared at1e-8;
full/omission arrays and source/key witnesses must match exactly. Models include
clock-bearing certificates and may differ in bytes; byte differences are reported.

The fixed127-replicate346 MAIN_NULL is the only matched-null reference; this is
not three new independently calibrated p-values. The nine Eye omission feature
vectors are absent from the authorized cache. Every fresh per-cohort omission
row is UNAVAILABLE, with346 scores labelled historical. No probabilities are
inverted, imputed or reused as new model predictions. Synthetic matched-omission
reliability and reference-rank calibration are generated normally.

`generated/COHORT/RESULT.json` and `REPORT.md` are deterministic scientific tables
and final prose generated by frozen saved_vector.py. `GENERATED_MANIFEST.json`
records all ignored bulk sizes/hashes after computation stops. Shell stdout logs,
clocks and input/output routing receipts are retained. Temporary caches stay under
generated; the sandbox denied lowering own-process priority, recorded explicitly.
