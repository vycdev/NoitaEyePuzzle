# Reproduce FREQSPLIT43

Use the repository root on the lane 2 Mac with the existing `~/eyeloop/venv/bin/python` and its CaDiCaL 3 extension. `START.json` records the original awake clock. To reproduce in a fresh workspace, first create a local start receipt from a fresh `CLOCK_UPTIME_RAW`/UTC sample with a 12,600-second cap.

`STAGE0.json` identifies each named source and its SHA-256. The 43-card English and Finnish packets, answers, root exports and language assets come from the step 1572 copy. The English suffix shuffle and 83-card English inputs, answer and compact encoder come from the step 1575 copy. If the step 1572 practice packets are missing, the pin script can use matching packet files from lane 3's step 1568 input and answer directories. The language tables must exist in the local step 1572 assets. The controller copies these files into `generated/fs1576` before any solver runs.

```sh
~/eyeloop/venv/bin/python -B scripts/fs1576_pins.py stage0
~/eyeloop/venv/bin/python -B scripts/fs1576_run.py 1 2 3 4
```

The Finnish seed is 15764302. The transfer seed is 15768304. The null suffix shuffle is the existing step 1575 draw with seed 15754398. The order, selected cube IDs, CPU caps and observations are in the frozen plan and stage receipts. The underlying formula and search use seed 1409. CPU boundaries and concurrent machine load can change the number of conflicts or the last completed cube.

The Mac supervisor converts Mach ticks before comparing sampled child CPU with the budget. The original freeze and this supervisor-only correction are both retained. Worker CPU caps use Python process time. Commit receipts carry final CPU from direct-child `wait4` and peak RSS from the supervisor. Snapshots are updated atomically and the paired runs are hashed before post-run grading. The ignored language assets and practice inputs support replay; the SAT clauses and learned state are built in memory.
