# Replay step 2085

From the repository root, use Python 3.12 with its standard library.

```sh
~/eyeloop/venv/bin/python -B scripts/nk2085_replay.py
```

The script reads only the seven archived receipt files named in `STAGE0.json`. It recomputes the historical menu sizes, pilot decision and archived Eye tails. `--checkpoint` was used once for the original timed run. The default command prints the replay results without writing files.

The historical [menu recipe](../natdeck_1802_20261126/STAGE1.json), [per-sheet manifest and histograms](../natdeck_1802_20261126/PILOT.json), [runner](../../scripts/nd1802_run.py) and [compiled statistic source](../../scripts/nd1802_score.cpp) remain in their original tracked locations. The step 2085 receipt gives their archived test scope and the hashes of the seven receipt inputs.
