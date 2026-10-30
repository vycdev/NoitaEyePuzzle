# Preparation only

The source is the pinned lane-2 original archive recorded in INPUT_CLOSURE.json. Do not substitute replay/rebuild files. The runner blocks pilot and full modes because mandatory pre-pilot controls and the freeze are incomplete.

```sh
TMPDIR="$PWD/results/key_source_grid_independent_recount_20261030/generated" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/controls481.py
TMPDIR="$PWD/results/key_source_grid_independent_recount_20261030/generated" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/recount481.py prep
```

The latter checks every closure member and overwrites the owned ignored preparation export. No producer tables are required. The comparator is an unfinished skeleton and must not be used as a comparison receipt.
