# Reproduce the stopped synthetic ladder

Use a disposable fresh output directory/checkout: compact writers refuse to overwrite receipts. All inputs are existing pinned public Gutenberg books; no Eye data is required. Python3.12, Node24, Apple clang++ with C++17; no extra package is used.

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/cycle3_propagation_solver_20261029/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p "$TMPDIR"
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py compile
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py development
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py freeze
node --v8-pool-size=1 scripts/cycle3_propagation_plants_20261029.cjs stage0
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py stage0
node --v8-pool-size=1 scripts/cycle3_propagation_plants_20261029.cjs pilot
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py run R0
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py evaluate R0
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py run R0 wrong
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py evaluate R0 wrong
~/eyeloop/venv/bin/python scripts/cycle3_propagation_debug_20261029.py
```

Adjust START for a new replay before freezing, record that replay separately, and preserve model/settings/seeds. Stop at the R0 accuracy failure. Do not run R1/R2 or generate Stage2 plants. The debug script is post-answer diagnostics, not fresh selection. The closeout script changes shared ledger/map and should run only in a disposable checkout for reproduction. New future plants require a new protocol and owner/orchestrator direction.
