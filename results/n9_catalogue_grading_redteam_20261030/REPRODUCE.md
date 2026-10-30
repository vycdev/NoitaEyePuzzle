Run from repository root with the archived lane 2 inputs present:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/reconstruct.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/archive_compare.py
```

This rebuilds only saved-score grading, witness replay and archival map comparisons, not an independent catalogue census.
