# Partial preflight and edit audit

Run from repository root on Python 3.12, one process and numerical pools of one:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/preflight.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/design_audit.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/corruption_sensitivity_independent_rebuild_20261029/policy_audit.py
```

Only Python standard library is used. Preflight parses the complete exposed predecessor records but exports no stored scores or statuses. It verifies the original git metadata and the two stream sizes and SHA-256 values. It runs physical replay before writing the selected baseline copy, a sequencing defect expressly recorded in the report. The audit does not implement the requested detector, graph or production finalizer. Generated files are ignored, with their byte counts and hashes in MANIFEST.json. These commands overwrite the partial generated and receipt files; preserve them before replay if they are needed as historical evidence.
