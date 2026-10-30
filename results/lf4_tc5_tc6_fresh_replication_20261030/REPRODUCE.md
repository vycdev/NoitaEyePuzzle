# Step 399 deterministic reconstruction

With the pinned read-only inputs present, choose a new alphanumeric tag and run:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_tc5_tc6_fresh_replication_20261030/rebuild_later.py NEWTAG
```

The wrapper uses a new replay clock and reconstructs the development and pilot stages that actually ran, comparing packets, scores, tables, finalizer output, bootstrap draws and report bytes against the ignored primary products. It independently revalidates original physical witnesses and nulls. No main cohort exists after PILOT_STOP. See GENERATED_MANIFEST.json for primary product hashes and INPUT_CLOSURE.json for exact dependencies.
