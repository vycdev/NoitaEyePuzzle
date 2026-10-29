# Reproduce the independent synthetic study

All original bulk is under this directory's ignored `generated/` and is hashed in GENERATED_MANIFEST.json. The tracked TABLES, BOOKS, PAIRED, HISTOGRAM and AUDIT files are compact post-seal receipts. INPUTS and PILOT_SEAL pin the historical executables, public books and scientific code; the latter's conversion applies to all new samples. MAIN_FREEZE records the pilot pass, fixed selectors, budget forecast, endpoints and final code hashes. The original 306 and 304 drivers are never launched.

The environment is Python 3.12 with scipy, Node and the nine public books at the pinned paths in `/Users/vycdev/code/NoitaEyePuzzle`. On a fresh owned destination, the historical production sequence was:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/test_instruments.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/run_stage.py rehearsal2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/clean.py rehearsal2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/rehearsal_route.py rehearsal2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/run_stage.py pilot
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/clean.py pilot
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/run_stage.py main
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/clean.py main
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/closeout.py
```

The original research runner enforces its recorded deadline and exclusively creates each destination. For a subsequent deterministic replay of exactly the frozen pilot or main IDs, choose a fresh alphanumeric tag; the replay wrapper removes only the expired clock check and changes only the owned destination, not the scientific settings:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/reproduce.py pilot FreshTag
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/reproduce.py main FreshTag
```

Each replay regenerates every selected source and packet, reruns the independent source and physical audits and both counters, seals streams, independently rebuilds all aggregate fields, renders the report, and performs the clean reconstruction and first-EN/FI regeneration. Compare its deterministic source, packet, pair, physical and aggregate hashes to the corresponding `generated/pilot/` or `generated/main/` entries in the manifest. `timing.json` and directory names are intentionally not deterministic. Altered ciphertext fixtures are instrumentation only; they are not legal family draws.
