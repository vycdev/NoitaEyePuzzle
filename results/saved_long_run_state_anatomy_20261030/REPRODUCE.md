# Reproduction

Use the six original main inputs at the exact paths in INPUT_AUTHENTICATION.json, the pinned original 597 and 598 source/key dependencies and public books. Start with an empty task-owned `generated/` directory; never overwrite historical outputs. The task-local worker637.cjs and machines637.cjs copy the 598 worker/machine solely to allow task-owned outputs, and do not modify the original scripts. On this Mac, with one process and numerical thread:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/saved_long_run_state_anatomy_20261030/precheck637.py
/Users/vycdev/eyeloop/venv/bin/python results/saved_long_run_state_anatomy_20261030/anatomy637.py controls
/Users/vycdev/eyeloop/venv/bin/python results/saved_long_run_state_anatomy_20261030/regenerate637.py 4
/Users/vycdev/eyeloop/venv/bin/python results/saved_long_run_state_anatomy_20261030/anatomy637.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/saved_long_run_state_anatomy_20261030/anatomy637.py main
/Users/vycdev/eyeloop/venv/bin/python results/saved_long_run_state_anatomy_20261030/regenerate637.py 8
/Users/vycdev/eyeloop/venv/bin/python results/saved_long_run_state_anatomy_20261030/validate637.py
```

The pilot must report feasible before the main scan. Canonical intervals, trace predicates, categories, seed-generated packets and tables should match; timing and checkpoint hashes will vary. The source/key regeneration invokes the original pinned producer definitions, whereas the scanner, forward trace, inverse-location validator and consumer are task-owned implementations. The manifest records this run's ignored files, including early failed harness logs; they are not needed to reproduce the canonical outputs.
