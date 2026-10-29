# Reproduction

Use a clean checkout of the publication commit on the owner Mac. Keep historical artifacts unchanged. Move aside this task's generated outputs before rerunning because packet writers intentionally use exclusive creation. The committed CLOCK_BASE and protocol record the original run; do not overwrite the original receipts when auditing. Run a reproduction in a separate repository-local checkout with its own output path, or archive this named task directory locally before a full rerun. Only the final `stage5` command opens the published scalar source; omit it to reproduce all synthetic stages without Eye contact.

Dependencies: macOS clang++ with C++17, Node, Python3.12 with NumPy/SciPy in the existing venv. No additional installation is needed. Nine public book paths and exact hashes are in SOURCE_AUDIT.json and the historical step63 protocol; all nine were available. No Windows-only ignored input is required.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p results/matched_dose_ratios_20261029/generated
export TMPDIR="$PWD/results/matched_dose_ratios_20261029/generated"
python scripts/matched_dose_ratios_20261029.py plan
python scripts/matched_dose_ratios_20261029.py stage1
python scripts/matched_dose_ratios_20261029.py stage2
python scripts/matched_dose_ratios_20261029.py stage3
python scripts/matched_dose_ratios_20261029.py stage4
python scripts/matched_dose_ratios_20261029.py stage5
python scripts/verify_matched_dose_ratios_20261029.py
python scripts/matched_dose_closeout_20261029.py
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

The recorded `plan` start is historical and its three-hour cap will intentionally reject a later full rerun. For a separately labelled reproduction, change the start literal to the fresh UTC start before generating new plans, keep all scientific settings/seeds unchanged, and record that clock-only change. Do not call stage3_summary_only unless resuming an interrupted summary from an already complete POWER_RAW.json. The original run needed that command solely for NumPy-boolean JSON serialization; this conversion is fixed in the published code.

Seeds: packing6600000..6600199, calibration6700000..6700023, power6800000..6800031, main6900000..6900127, dose-zero controls7000000..7000031; deterministic plan replay6600200. Source sampler/key encoder formulas and source pins remain exactly declared in PLAN.json. Compare feature counts and decisions, not runtime/RSS/compiler-binary hashes. Every packet is decoded with its supplied synthetic key before measurement. Counter/detector regression is inherited unchanged from step65 and historical code-byte preservation is independently checked. The scalar validator reads only synthetic bulk and EYE_LOOKUP.json, never the original published Eye receipt.

At most two native single-thread workers run at once, with an asynchronous waiting controller. Generation, compilation and workers are sequenced. All task/cache/compiler writes are repository-local. Bulk hashes and sizes are in GENERATED_MANIFEST.json; executables and plant packets are ignored.
