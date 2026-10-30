# Step 671 reproduction

Use `/Users/vycdev/eyeloop/venv/bin/python`, one numerical thread, a fresh empty task-owned `generated/` and the exact 644 main files at the source path pinned in AUTH.json. This run adapted the independently written 647 census, validation and rebuild scripts; it did not import 644 measurement or weighting reducers. The source/key/null/detector factory and physical codec are shared. Do not read any Eye inputs, private fixture or historical answers.

Run sequentially from the repository root. Set `PYTHONDONTWRITEBYTECODE=1`; the scripts restrict numerical thread counts. `pilot.py` creates an initially empty `generated/factory_rerun` and must not overwrite an existing reproduction.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/controls.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/extra_controls.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/pilot.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/pilot_extra.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/main.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/validation_run.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/rebuild_independent.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/replay.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/derive.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/pin_code.py
```

Bootstrap seed is 67120261030, 2,000 whole-block draws within actual language/book strata. Factory seed namespace is 644000000. Its Node invocation is `node --single-threaded --v8-pool-size=1` with jobs, destination and deadline, under the script's owned environment. The hard-coded original start in `main.py` and `pilot.py` must be updated for a later reproduction; do not alter model definitions or the success rule. Numerical outputs reproduce, but timing, checkpoints and IO paths vary. The first pilot and interrupted pre-control main were uncredited; their failed/test receipt is preserved under generated receipts.

After numerical validation, regenerate the compact local output manifest with `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/r63_main_book_leverage_redteam_20261030/manifest.py`.
