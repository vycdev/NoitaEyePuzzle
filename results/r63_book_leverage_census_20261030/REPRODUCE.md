# Step 647 reproduction

From a fresh lane checkout with the authenticated step 632 checkout at `/Users/vycdev/code/NoitaEyePuzzle`, use `/Users/vycdev/eyeloop/venv/bin/python` and Node. Only the exact confirmation jobs, packets and scores listed in AUTH.json are read from ignored 632 outputs. `prepare.py` verifies their 632 manifest hashes, the 84 adapted files against commit 50a3a0b0, and the public-book/fixture pins, then copies that closure into empty task-owned `generated/producer_check/`. It runs the unchanged supplied-source generator for eight saved blocks with `EDIT_NAMESPACE=632000000`, single-threaded V8, and task-owned temporary/cache paths. The absolute source path in `census.py` is intentional; update it only if the authenticated source checkout moves.

Create an empty `results/r63_book_leverage_census_20261030/generated/` in the reproduction checkout. Never remove source or other lanes' artifacts. Run sequentially:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_book_leverage_census_20261030/prepare.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_book_leverage_census_20261030/pilot.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_book_leverage_census_20261030/run_census.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_book_leverage_census_20261030/validate.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_book_leverage_census_20261030/rebuild_independent.py
```

The numerical tables and bootstrap are deterministic; timing, clock records and Node IO paths are environment-dependent. Compare `generated/census/tables.json`, `generated/census/table.md`, and `generated/bootstrap.json` with the committed TABLES.json, TABLE.md and BOOTSTRAP.json. The saved 632 scores are consulted only after the own summaries are saved, except the two specifically exposed corner/noncorner control selections. The shared 632 `second599.py` supplies its independently implemented inverse-location physical codec; all lag, graph, floor, assignment, weighting, deletion, resampling and production-table reducers are task-owned. The separate slow passage discovery, second graph route and full table rebuild are task-owned too. The generator and input code closure alone are shared. The original and rerun producer directories both remain under ignored generated storage; the first served the early exposed fixture and the second is the timed empty-storage replay. The generated manifest records their hashes, not a promise that timing or absolute-path IO receipts will reproduce byte for byte.
