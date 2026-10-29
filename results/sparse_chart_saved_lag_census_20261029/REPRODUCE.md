# Step 296 reproduction and audit

Use the supplied venv and one worker from the repository root. Set `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`. The only historical data paths read are the original step 283 jobs, packet/score streams, manifest, seals and run audit under `/Users/vycdev/code/NoitaEyePuzzle/results/sparse_delay_chart_20261029/`; the earlier physical-helper scope violation is disclosed in the report. No historical replay writer is run.

Original executed order after the initial partial preparation was:

```
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/rehearse.py
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/workflow.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/workflow.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/workflow.py census
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/workflow.py finalize
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/clean_rebuild.py
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/historical_compare.py
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/postseal_compare.py
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/qualification.py
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/report_tables.py results/sparse_chart_saved_lag_census_20261029/generated/tables.json results/sparse_chart_saved_lag_census_20261029/TABLES.csv
```

Reproduce in an owned copy of this task directory with its own `generated/`: these commands overwrite task-local generated files and administrative receipts. Preserve `FREEZE.json` and the original receipts when checking existing closure; do not run `freeze` again for verification. `workflow.py finalize` and `clean_rebuild.py` verify frozen inputs/code and the original closed-stream hash before rebuilding. The exact file hashes and sizes from this delivery are in GENERATED_MANIFEST.json. The two post-seal comparator helpers were created after closure and are explicitly not part of the original freeze. The full and pair-deleted saved scores are compared with the matching pair sets. No historical score measurement is needed before new closure.
