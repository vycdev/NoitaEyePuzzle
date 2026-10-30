# Step 663 reproduction

Use a clean task-owned reproduction directory and checkout of the authenticated closures; do not overwrite these historical outputs. The source/key factory and canonical discovery are the 644 files and nine books under `/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/`; the authentication receipts record every checked path and hash. All generated inputs are synthetic. The absolute Python is `/Users/vycdev/eyeloop/venv/bin/python`; all numerical libraries and Node workers are restricted to one thread. The historical clock deadline in `runner663.py` expires after this run; in a clean reproduction only, change `START` as a clock-only adjustment before sealing, and use the new absolute deadline in the first Node preparation command. This changes the implementation hash but no model, trial IDs, scoring rules or budget.

From the repository root, create empty owned `generated/tmp` and `generated/cache`, then run serially with `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`, and `TMPDIR` set to that owned tmp directory. The historical preparation deadline shown below is `1793363488` (2026-10-30 12:31:28 UTC). In a clean replay replace it with the new preparation deadline.

```sh
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/precheck.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/auth644.py
node --single-threaded --v8-pool-size=1 results/r63_encoder_rebuild_20261030/tiny_controls.cjs "$PWD/results/r63_encoder_rebuild_20261030/TINY_CONTROLS.json"
EDIT_NAMESPACE=663000000 NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/public UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 results/r63_encoder_rebuild_20261030/physical_controls.cjs "$PWD/results/r63_encoder_rebuild_20261030/PHYSICAL_CONTROLS.json"
EDIT_NAMESPACE=663000000 NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/public UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 results/r63_encoder_rebuild_20261030/produce663.cjs '[662900000,662900001,662900003,662900004]' "$PWD/results/r63_encoder_rebuild_20261030/generated/preparation.jsonl" 1793363488
node --single-threaded --v8-pool-size=1 results/r63_encoder_rebuild_20261030/detect663.cjs "$PWD/results/r63_encoder_rebuild_20261030/generated/preparation.jsonl" "$PWD/results/r63_encoder_rebuild_20261030/generated/preparation_discovery.jsonl"
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/controls663.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/study663.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/study663.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/study663.py main
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/study663.py validate
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/validate_fix663.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/empty_seed663.py
node --single-threaded --v8-pool-size=1 results/r63_encoder_rebuild_20261030/queue_check663.cjs "$PWD/results/r63_encoder_rebuild_20261030/QUEUE_CHECK_663.json"
```

The `validate` command intentionally reproduces the preserved first attempt: it completes 32-packet discovery then raises an assertion because it requests six Finnish books from four seed-replay slots. Continue with `validate_fix663.py`, which preserves that attempt and implements the frozen balanced eight-block seed rule. The separate empty-seed step verifies that generation starts in an entirely empty owned directory. `DRAFT_COHORT.json` preserves the pre-pilot fixed IDs; do not rerun `freeze.py`, which recreates that draft with a new timestamp. Scripts use exclusive creation for bulk outputs, and the frozen implementation hashes are checked before every cohort/validation.

The independently expressed consumer is invoked by `validate_fix663.py`; it recreates JSON, Markdown and 2,000 bootstrap draws from saved scores. The manifest records every original generated file, including failed-attempt discovery input/output and copied public sources. No null or Eye data is used.
