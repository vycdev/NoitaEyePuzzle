# Reproduce step 500

Requires the exact completed lane 3 step 489 saved packets and jobs at the absolute read-only paths in `run.cjs`; their hashes and frozen code pins are in FREEZE.json. Run from repository root. All outputs and temporary files stay in this task's ignored generated directory. These commands reproduce the exploratory recount and do not repair its retrospective control failure.

```
node --single-threaded --v8-pool-size=1 results/forced_repeat_calibration_independent_recount_20261030/prepare.cjs
node --single-threaded --v8-pool-size=1 results/forced_repeat_calibration_independent_recount_20261030/run.cjs pilot
node --single-threaded --v8-pool-size=1 results/forced_repeat_calibration_independent_recount_20261030/run.cjs census
mkdir -p results/forced_repeat_calibration_independent_recount_20261030/generated/rebuild-work/generated
cp results/forced_repeat_calibration_independent_recount_20261030/{recount.cjs,run.cjs,comparator.cjs} results/forced_repeat_calibration_independent_recount_20261030/generated/rebuild-work/
node --single-threaded --v8-pool-size=1 results/forced_repeat_calibration_independent_recount_20261030/generated/rebuild-work/run.cjs rebuild
/Users/vycdev/eyeloop/venv/bin/python results/forced_repeat_calibration_independent_recount_20261030/compare.py
```

Census and rebuilt rows and summaries should have the matching hashes in BULK_MANIFEST.json; `compare.py` reads the six historical tables only after a sealed census and compares the requested endpoint arithmetic. It was written after exposure, as the report discloses. `PREPARATION.json` tests do not independently regenerate seeds and its historical-comparison mock is not the later comparison implementation. Fixture paths are recreated by `prepare.cjs`; preserve any needed ignored files before rerunning.
