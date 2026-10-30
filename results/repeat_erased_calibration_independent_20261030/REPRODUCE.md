# Reproduction

Python: `/Users/vycdev/eyeloop/venv/bin/python`; Node: `node --single-threaded --v8-pool-size=1`. Set numerical thread environment variables to one (study579.py does so) and use one worker. All paths below are relative to repository root. Preserve the existing outputs; for a clean replay, use an isolated copy of this task directory with an empty `generated` directory. `restore579.py` restores only the exact public dependency paths and byte hashes in SPEC from this checkout or the named lane-13 checkout, and writes the namespace-modified worker copy. The code's fixed 2026-10-30 deadline intentionally prevents a new scientific run under this old freeze. For a newly authorized run, choose a fresh namespace and budget, freeze the changed protocol before generating data, and update START/END and seeds; do not overwrite these receipts.

```
python results/repeat_erased_calibration_independent_20261030/restore579.py
python results/repeat_erased_calibration_independent_20261030/study579.py development
python results/repeat_erased_calibration_independent_20261030/fixtures579.py
python results/repeat_erased_calibration_independent_20261030/study579.py calibration
python results/repeat_erased_calibration_independent_20261030/study579.py pilot
# main only if pilot passes; it did not here
python results/repeat_erased_calibration_independent_20261030/study579.py rebuild
python results/repeat_erased_calibration_independent_20261030/run_replay579.py
python results/repeat_erased_calibration_independent_20261030/run_compare579.py
python results/repeat_erased_calibration_independent_20261030/run_source_replay579.py
python results/repeat_erased_calibration_independent_20261030/report579.py
```

For this completed run the generated packet/table files are recorded in MANIFEST.json. Rebuild output compares canonical JSON against the owned calibration table and pilot table; physical replay and cross-implementation comparison are separate. The mirror is reconstructed only from pinned dependencies, never from Eye arrays. The corrected nesting fixture was checked separately after the scientific run; the independent comparator correction did not change scientific tables.
