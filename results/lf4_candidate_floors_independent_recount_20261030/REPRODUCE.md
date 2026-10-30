# Step 454 reproduction

Read-only historical source: `/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/`. The producer manifest authenticates the packet, score, final and bootstrap files. The selected output contains synthetic plaintext and keys and stays ignored. Commands use one process and numerical pools of one. Replace `NEW_EMPTY_DIRECTORY` with a new, empty path under this task's ignored `generated/` directory; run from the repository root.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/rehearse454.py
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/recount.py select NEW_EMPTY_DIRECTORY
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/recount.py measure NEW_EMPTY_DIRECTORY 16
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/recount.py measure NEW_EMPTY_DIRECTORY 256
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/report454.py NEW_EMPTY_DIRECTORY compare
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/supplement454.py NEW_EMPTY_DIRECTORY
/Users/vycdev/eyeloop/venv/bin/python results/lf4_candidate_floors_independent_recount_20261030/postcheck454.py NEW_EMPTY_DIRECTORY
```

Reproduction is necessarily after outcome exposure; the original seal order and pre-pilot omissions are recorded in the report. `supplement454.py` and `postcheck454.py` were written after exposure and do not alter the frozen consumer. The original source paths are machine-specific and must exist as authenticated historical artifacts.
