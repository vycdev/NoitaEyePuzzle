# Reproduction

From the repository root, with the six authenticated original main files in the lane 7 and lane 12 paths listed in INPUTS.json, the pinned public sources and original committed generator dependencies present, run:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/saved_first_event_h_census_20261030/census630.py
```

The task-owned worker is a copy of step598's generator with its input manifest path adapted to allow task-owned job and output files; the copied physical machine and all historical source/key functions are shared replay dependencies. Each generator runs synchronously with one Node worker. Generated storage contains complete rows, pilot and rebuild, synthetic-only pre-placement summary, regenerated packets, rehearsals and stage checkpoints. The script rewrites its own task outputs; run in a disposable checkout or preserve the receipts first. Exact hash and size pins for generated files are in GENERATED_MANIFEST.json. Clock records vary on replay. The independent inverse-location machine and two event scanners are implemented in census630.py; no producer hazard counter is imported.
