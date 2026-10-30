# Corrected continuation reproduction

The source allowlist, one-worker settings and historical paths are in REPRODUCE.md and GENERATED_MANIFEST.json. `NEW_EMPTY_DIRECTORY` must be a new empty directory under this task's ignored `generated/`. These commands reproduce a continuation frozen after the first audit's results were exposed; they do not create a blind study.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/continuation_rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/continuation_pipeline.py select NEW_EMPTY_DIRECTORY
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/continuation_pipeline.py measure NEW_EMPTY_DIRECTORY 16
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/continuation_pipeline.py measure NEW_EMPTY_DIRECTORY 256
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/continuation_pipeline.py numerical NEW_EMPTY_DIRECTORY
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/continuation_pipeline.py compare NEW_EMPTY_DIRECTORY
```

Freeze and pilot receipts precede the continuation's selected measurements, and CONTINUATION_SEAL.json records hashes for the numerical report before the continuation comparison. The full eight-product clean-directory comparison and historical score/gate checks are in CONTINUATION_VALIDATION.json; bulk hashes are in CONTINUATION_MANIFEST.json. The original freeze, pilot and deviations are retained separately and unmodified.
