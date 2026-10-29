# Reproduction

Run from repository root with the explicitly named step121/141 confirmation files present at the absolute paths in `step174.py`, no bytecode, one worker, and numerical pools set to 1:

```
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_reader_reachability_census_20261029/step174_rehearsal.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_reader_reachability_census_20261029/step174.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_reader_reachability_census_20261029/step174_verify.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_reader_reachability_census_20261029/step174_tiny_legal.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_reader_reachability_census_20261029/step174_keyaudit.py
```

Running appends fresh clock entries and changes timestamps in the independent/key-audit receipts; compare numerical and identity fields, not byte hashes, on a reproduction. Original generated files are ignored and their sizes/hashes are in GENERATED_MANIFEST.json. The verifier and post-census controls are independent checks, not a retroactive pre-census seal. Input manifests authenticate full packet and score files before selection; do not substitute cohorts.

The original pre-census seal and code are unchanged. The continuation rehearsal and exact repeat were conducted after the original results were known; see CONTINUATION_REPLAY.json.
