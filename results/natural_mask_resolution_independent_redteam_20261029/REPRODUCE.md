# Reproduce the incomplete preparation

From the repository root, with the Python 3.12 environment and numerical pools restricted to one:

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/test_instruments.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/natural_mask_resolution_independent_redteam_20261029/rehearsal.py
```

These are instrument-only checks, not the production study, pilot or clean reconstruction. No generated bulk was produced. INPUTS.json records the historical hash checks and PLANNED_RESOLUTION.json records preparatory selectors and calculations; neither seals an executable main experiment.
