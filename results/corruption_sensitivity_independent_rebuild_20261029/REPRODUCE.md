# Reproduction and preservation

Python 3.12.15, SciPy 1.18.1 and Node v24.21.0; run one process at a time with `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`. All paths below are relative to the repository root. Preserve the sealed files and receipts: these commands write/append their named outputs. To reproduce, copy this task directory into a fresh ignored working directory and adjust task paths in commands as appropriate; do not overwrite historic receipts. The predecessor clone and named baseline are read-only. `preflight.py` parses complete original records before extracting design fields and does not claim blindness.

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/preflight.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/design_audit.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/policy_audit.py
node results/corruption_sensitivity_independent_rebuild_20261029/fixtures.cjs results/corruption_sensitivity_independent_rebuild_20261029/generated/fixtures_302.json
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/tiny_controls.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/produce.py prepare pilot
node results/corruption_sensitivity_independent_rebuild_20261029/measure.cjs results/corruption_sensitivity_independent_rebuild_20261029/generated/pilot_input.jsonl results/corruption_sensitivity_independent_rebuild_20261029/generated/pilot_measure.jsonl
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/produce.py final pilot
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/render.py pilot
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/controls.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/comparator_fixture.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/produce.py prepare main
node results/corruption_sensitivity_independent_rebuild_20261029/measure.cjs results/corruption_sensitivity_independent_rebuild_20261029/generated/main_input.jsonl results/corruption_sensitivity_independent_rebuild_20261029/generated/main_measure.jsonl
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/produce.py final main
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/render.py main
```

`OUTPUT_SEAL.json` was written over the main input, measurements, closed rows, tables and rendered reports before `compare.py` accessed the full original comparators. Run `compare.py` and `posthoc_audit.py` only after verifying the seal. `posthoc_fixtures.py` contains the additional post-seal actual-chooser test; it was not a pre-main control. The clean run copied the frozen measure/finalizer/report code and required owned inputs to `generated/clean/`, ran those same commands there, and byte-compared the resulting measurement, closed-row and table files. Fixture mutation files, the development probe and independent output are retained as ignored files with sizes/hashes in MANIFEST.json. Preparation chronology and limitations are stated in the report; clean regeneration cannot change them.
