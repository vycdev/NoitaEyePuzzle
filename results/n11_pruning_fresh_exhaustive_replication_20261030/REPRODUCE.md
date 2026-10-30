# Reproduction

With the pinned repository inputs and the explicitly named Python environment,
run from the repository root:

```
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/n11_pruning_fresh_exhaustive_replication_20261030/reproduce477.py
```

This compiles the three frozen routes, regenerates each pilot packet from its
fixed tag, and builds and compares scientific products and numerical prose in
fresh `generated/manual_reproduce_TAG` directories. If those owned directories
already exist, rename or remove them before a repeat. The reproduction driver disables only the historical campaign clock; the
frozen scientific code remains unchanged. The bulk SHA-256 and sizes are in
GENERATED_MANIFEST.json. The frozen main was not run.
