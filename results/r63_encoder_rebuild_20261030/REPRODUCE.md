# Preparation reproduction

From the repository root, with the authenticated lane-1 644 committed closure and its nine public books present, run serially. Outputs below overwrite only this task's receipts; no pilot or main data is generated. Start from an empty task-owned `generated/public` directory if replaying the copies.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/precheck.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_encoder_rebuild_20261030/auth644.py
node --single-threaded --v8-pool-size=1 results/r63_encoder_rebuild_20261030/tiny_controls.cjs "$PWD/results/r63_encoder_rebuild_20261030/TINY_CONTROLS.json"
EDIT_NAMESPACE=663000000 NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/public TMPDIR="$PWD/results/r63_encoder_rebuild_20261030/generated/tmp" UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 results/r63_encoder_rebuild_20261030/physical_controls.cjs "$PWD/results/r63_encoder_rebuild_20261030/PHYSICAL_CONTROLS.json"
```

The draft cohort file includes creation time; running `freeze.py` changes that timestamp and is not byte-for-byte replay. Nothing here implements the required pre-pilot scientific counters or final runner. A successor must finish and seal those before proceeding.
