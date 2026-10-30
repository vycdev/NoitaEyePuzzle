# Reproduce the failed controls

From the repository root, run each command separately; both pilot invocations must fail at the control assertion. They are retained for failure inspection, not scientific use.

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=results/completion_bound_independent_replication_20261030 /Users/vycdev/eyeloop/venv/bin/python results/completion_bound_independent_replication_20261030/generated/pilot_before_fix.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/completion_bound_independent_replication_20261030/pilot.py
```

The ignored generated file is authenticated by GENERATED_MANIFEST.json. Neither command reaches the finite or N83 pilot.
