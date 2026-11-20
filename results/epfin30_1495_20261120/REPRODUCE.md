# EPFIN30 reproduction

Use macOS and the repository's Python 3.12 environment with python-sat
1.9.dev17 and NumPy 2.5.4. The clock receipt is specific to the recorded
host uptime. For a new run, record UTC, `time.clock_gettime_ns(time.CLOCK_UPTIME_RAW)`,
free bytes, and an awake cap of 12,600 seconds in the task's START receipt.

The exact archive input paths and digests are in [PINS.json](PINS.json).
The two development labels for fi0 refer to the same packet, opening
domains, and answer. The opened 31-card key comes from step 1457.
Run the stages sequentially from the repository root with one worker.

```sh
~/eyeloop/venv/bin/python -B scripts/epf1495_stage0.py
~/eyeloop/venv/bin/python -B scripts/epf1495_run.py stage1
~/eyeloop/venv/bin/python -B scripts/epf1495_run.py stage1-baselines
~/eyeloop/venv/bin/python -B scripts/epf1495_run.py stage1-extension
~/eyeloop/venv/bin/python -B scripts/epf1495_decide.py
```

If the decision writes STAGE2_FREEZE.json, run the frozen menu once.

```sh
~/eyeloop/venv/bin/python -B scripts/epf1495_run.py stage2
```

The archived seed is 1409. The 58 hidden-letter coordinates are sampled
from 578 slots without replacement with seed 1495. The 12 seven-card
toys use seed 1483007. Raw solver snapshots, toy transcripts and logs
stay in the task's ignored generated directory. The compact receipts
contain their hashes. Elapsed times depend on available CPU.
