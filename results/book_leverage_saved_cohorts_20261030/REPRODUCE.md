# Identity precheck

From the repository root, with the three source clones at the paths recorded in PRECHECK.json:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/book_leverage_saved_cohorts_20261030/precheck605.py
```

Compare parsed JSON except for the run UTC. The command rewrites only this task's PRECHECK.json. It reads the named jobs, row identities and original packets; it does not compute their scientific scores or read Eye data. The input pins authenticate the exact saved files. No bulk outputs were created.
