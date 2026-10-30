# Reproduction

From this repository root, with the six original main inputs at the absolute lane-7/lane-12 paths in INPUTS.json and matched committed manifests, run in an empty owned `results/saved_qt_lf4_run_census_20261030/generated/`. No Eye data or pilot/null inputs are required. Use one process and numerical thread:

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/saved_qt_lf4_run_census_20261030/run619.py
/Users/vycdev/eyeloop/venv/bin/python results/saved_qt_lf4_run_census_20261030/validate619.py
```

Canonical JSON rows, summaries, witness identities and deterministic bootstrap should agree. Clock records, pilot runtime, original absolute paths, and generated-manifest hashes for those time-varying receipts will differ. The manifest records the files from the actual two-pass run, including its checkpoints. Re-export is a verified selection from authenticated packets, not seed regeneration. The corrected fault fixtures were run after an earlier census and are not credited as pre-census mutant tests.
