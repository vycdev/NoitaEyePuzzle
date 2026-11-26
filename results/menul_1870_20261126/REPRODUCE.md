# Replay the supplied-site practice experiment

The [freeze](FREEZE.json) pins the W4 reader, narrowed ranker, exact move restriction, source and framing files, and both arms' common work schedule. The [source audit](SOURCES.json) records the public editions and normalized hashes. The packet receipts record the seeds, supply cuts, and expected hashes. All packets belong to the synthetic practice experiment.

Use the Apple Silicon checkout with Python 3.12 from `~/eyeloop/venv`. Keep the copied native assets and source exports under the experiment's ignored `generated/` directory. The 1791 asset hashes and the compiler input for the narrowed ranker are in the freeze and the [build receipt](BUILD.json).

```sh
~/eyeloop/venv/bin/python -B scripts/ml1870_run.py replay
```

This regenerates the opened packets and planted keys in memory, checks their hashes, and re-encrypts any saved witness. The original experimental entry points are `stage0`, `stage1`, `freeze`, `stage2`, and `stage3`. The freeze entry point publishes the pre-draw protocol.
