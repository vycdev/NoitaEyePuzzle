# Reproduce PINSOLVE38

Use a separate macOS clone and reproduction remote with a four-hour awake clock. Use `~/eyeloop/venv/bin/python`, the pinned 1497 Python packages, and the archive blobs verified by [CALIBRATION.json](CALIBRATION.json), [the earlier archive intake](../agree38_1502_20261120/STAGE0.json), and [the step 1502 dev records](../agree38_1502_20261120/DEV_INPUTS.json). The 1493 and 1498 generated pools are read-only under the sibling lane-2 clone. Work files, caches, logs, witnesses and raw pools are under `results/pinsolve38_1503_20261120/generated/pin1503/`. Use a local `START.json` with the same schema as the recorded clock and a fresh `CLOCK_UPTIME_RAW` sample.

```sh
export PYTHONDONTWRITEBYTECODE=1
~/eyeloop/venv/bin/python -B scripts/pin1503_run.py calibrate
~/eyeloop/venv/bin/python -B scripts/pin1503_run.py freeze
~/eyeloop/venv/bin/python -B scripts/pin1503_run.py dev
```

A calibration or development stop is terminal for this protocol. If development passes, supply four public book descriptors under `books` in `generated/pin1503/fresh_candidates.json` relative to the result directory. Use the fields in the step 1502 reproduction instructions, with first-publication evidence for both Finnish works. The sampler reserves the works, checks aliases, and keeps seeds outside the solver export. The actions below verify publication before proceeding.

```sh
~/eyeloop/venv/bin/python -B scripts/pin1503_fresh.py begin
~/eyeloop/venv/bin/python -B scripts/pin1503_fresh.py prepare
~/eyeloop/venv/bin/python -B scripts/pin1503_fresh.py seal
~/eyeloop/venv/bin/python -B scripts/pin1503_fresh.py solve
~/eyeloop/venv/bin/python -B scripts/pin1503_fresh.py grade
```

On a sealed handoff stop after publishing the handoff receipt. A completed run can be replayed using the published reveal and packet commitments. A timed search can produce a different pool on a different machine. The bulk manifest hashes recorded outputs without publishing the texts.
