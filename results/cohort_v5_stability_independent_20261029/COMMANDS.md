# Step 269 command record

All commands ran from `/Users/vycdev/code/NoitaEyePuzzle-lane15`, serially. Initial development invoked `python3` (macOS Python 3.9.6); `python` was absent. The pre-freeze capability, scalar replay, comparator rehearsal, freeze, pilot and production commands used `/Users/vycdev/eyeloop/venv/bin/python` (3.12.15). For Python 3.12 commands the following environment was set: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPYCACHEPREFIX=results/cohort_v5_stability_independent_20261029/generated/pycache`. This prefix was removed after completion as disposable cache. Initial 3.9 module cache was also removed. The initial precheck, lag, physical, scalar and saved-window structure command script names are below; the first Q4 join error and its rerun are documented in the report.

```text
python3 results/cohort_v5_stability_independent_20261029/precheck.py
python3 results/cohort_v5_stability_independent_20261029/lag_audit.py
python3 results/cohort_v5_stability_independent_20261029/physical.py
python3 results/cohort_v5_stability_independent_20261029/scalar_audit.py
python3 results/cohort_v5_stability_independent_20261029/structure_audit.py
node results/cohort_v5_stability_independent_20261029/o3_detector.cjs
python3 results/cohort_v5_stability_independent_20261029/build_rows.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/o3_marginal_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/fixtures269.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/scalar_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/summary_compare.py prepare
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/freeze269.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/pipeline.py pilot 64
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/pipeline.py audit-pilot 64
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/pipeline.py main 4096
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/pipeline.py audit-main 4096
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/historical_compare.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/summary_compare.py compare
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/postseal_reconcile.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/postseal_summary_reconcile.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/postseal_literal_counts.py
/Users/vycdev/eyeloop/venv/bin/python results/cohort_v5_stability_independent_20261029/postseal_historical_replay.py
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```

The synthetic comparator rehearsal additionally invoked `historical_compare.compare` on identical and deliberately modified local fixture grids under temporary synthetic seal files; those seals were deleted before the real freeze. `postseal_reconcile.py` was rerun after extending it to distinguish equal multisets in different order. Timing, finalizer, hash and gate receipts record the exact phases. `main.jsonl` and the independent validation were sealed before opening step 231's numeric main, TABLES and FULL_COHORT files or implementation. The comparator and schema-specific replay were used only after those seals; neither generates a replacement seed or modifies the main output.
