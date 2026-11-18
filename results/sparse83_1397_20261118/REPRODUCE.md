# Replay SPARSE83

Use the macOS arm64 Python 3.12 venv with NumPy and Apple clang 21. Each measured solver call runs a single native worker. The Mac awake clock controls the native deadline and the outer watchdog. The watchdog samples only its own child for the 4 GiB resident cap. Replay uses a new ignored directory and preserves the original receipts.

```sh
(
  export SF1397_REPLAY=replay1
  py=/Users/vycdev/eyeloop/venv/bin/python
  "$py" -B scripts/sf1397_run.py init &&
  export TMPDIR="$PWD/generated/sf1397/replays/$SF1397_REPLAY/tmp" &&
  export XDG_CACHE_HOME="$PWD/generated/sf1397/replays/$SF1397_REPLAY/cache" &&
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 &&
  "$py" -B scripts/sf1397_tables.py &&
  "$py" -B scripts/sf1397_run.py build &&
  "$py" -B scripts/sf1397_run.py validate &&
  "$py" -B scripts/sf1397_run.py stages &&
  "$py" -B scripts/sf1397_close.py
)
```

Inputs are the five exact locally copied 1366 packets and the serialized 1395 text rungs in `generated/fq1395/inputs/`. The 1366 plant seeds are 1366001 and 1366002, and the null seed is 1366099. The toy generator seed is 1397007 and the restricted-bank decoy seed is 1397083. The historical comparison uses the fixed 6,951 branch records from the sealed 1395 replay, previously matched to 1378. Rates and later branches can vary under the native time and frontier limits.

`FREEZE.json` binds settings, input hashes and table hashes. The runner rebuilds the four tables from the pinned public 1292 and 1370 corpora. The canonical Gutenberg endpoint failed for PG 11940 during this run, so its exact pre-existing public corpus copy supplied those bytes. The normalized source and rebuilt table hashes were checked. The old and new source and binary hashes and complete sparse diff are in `BUILD.json` and `FILTER.diff`. The restricted dense control uses the original 1395 propagation code with its known-legal bank loaded directly, the same row pool used by the sparse control.

A propagation pass processes the queue entries pending at the start of the pass in their existing order, followed by reconciliation of the row counts. Each root checkpoint records setup time, every completed pass and its exact per-letter totals, and a partial pass if capped. A partial pass can leave cache counts pending the next reconciliation. The root output also keeps the current forward domains for independent planted-row membership checking.
