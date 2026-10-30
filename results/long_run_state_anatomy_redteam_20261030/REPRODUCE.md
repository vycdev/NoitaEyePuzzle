# Reproduce the stopped control

From the repository root, with the six input paths and manifests in `AUTH.json` present:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/long_run_state_anatomy_redteam_20261030/redteam.py
```

The current code is the failed rerun, not a validated production pipeline. It rehashes the six inputs, then stops at the documented fixture assertion. The first version and single attempted change are recorded in `FAILED_CONTROLS.md`. Its incomplete physical engine and consumer have not earned validation. Input authentication checks size, SHA-256 and the presence of the hash in the stated original manifest; it does not claim to independently authenticate the manifest itself.
