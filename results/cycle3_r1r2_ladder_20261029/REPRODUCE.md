# Reproduce the bounded R1 pilot

Use a disposable checkout at baseline02f1c16d plus this commit, with fresh task output directories. Compact writers refuse to overwrite receipts. No Eye data or private fixture is needed. Python3.12, Node24 and Apple clang++ C++17; no extra dependency. Put the nine pinned public books at the exact protocol paths under NOITA_DATA_ROOT, which may point to an existing local research checkout. Existing public inputs matched all pins; no network regeneration was needed.

```sh
export PYTHONDONTWRITEBYTECODE=1
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
export TMPDIR="$PWD/results/cycle3_r1r2_ladder_20261029/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p "$TMPDIR"
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_prepare_20261029.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py compile
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py development
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py freeze
node --v8-pool-size=1 scripts/cycle3_r1r2_plants_20261029.cjs pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py evaluate
```

For a later replay, change the replay START before freezing, record that as a separate protocol, preserve seeds/model/budgets, and regenerate/check the native source with the preparation script. Stop if both orderings0/2. Do not generate main/R2/tiebreak plants after that stop. The closeout script updates shared ledger/map and should run only in a disposable checkout; it is not part of solver selection. Generated answers and keys are hashed only after all outputs are sealed; separate directories are not access-controlled blinding.
