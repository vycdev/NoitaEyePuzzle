# Step 126 reproduction

Python 3.12 with SciPy and Node are required. The exact code, all input paths and hashes, old-protocol authentication, seed allocation and frozen rules are in `PROTOCOL.json` and `PROTOCOL.sha256`. `PRECHECK_PASS.json` records the 24 fully authenticated saved comparisons and its timestamp. `CLOCK.jsonl` records ordering; `SEAL.json` predates `CONFIRM.json` evaluation. Ignored synthetic files are listed by size and hash in `GENERATED_MANIFEST.json`.

The original run, from the repository root, used:

```
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/two_class_sequenced_redteam_20261029/step126_run.py
```

It is deliberately not an overwrite-safe rerun: it retains the original 3-hour UTC cap and Node opens packet files exclusively. For an audit, inspect the scripts and verify pins, saved receipts and generated hashes first; a reproduction adapter must preserve the recorded controller and generated artifacts, use a separate repository-local output directory, and disclose any clock/path adaptation. The generator admits only the exact authenticated old replay job list without the precheck; fresh namespaces require a passing receipt with the matching protocol and intact input/code hashes. The 109 source and detector, reader/uniform factory and card scorer are shared, while key/transition/pull code is the task-local step113 rewrite; step126 independent scatter/scalar and pinned step109 onset counters provide the separate physical/return checks.
