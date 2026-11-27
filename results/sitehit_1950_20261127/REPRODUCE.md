# Reproduce the site-hit study

This run uses the four opened practice draws from step 1941. The allowlist is
the step 1941 practice freeze, draw receipt, rank table, four answer and eight
120-letter packet paths, the pinned public editions, and the published framing
entry in the step 1761 protocol. For prior results, it uses the named step
1942 and 1943 reports and the owner ledger and map. All local writes go to
the step 1950 files. [Intake source](../../scripts/sh1950_intake.py)

In a disposable clone containing the step 1941 generated files, first set
`START.json` to the current UTC and `CLOCK_UPTIME_RAW` pair, with a 1,200 s
intake deadline and 14,400 s overall deadline. After intake, write the current
awake time plus 4,500 s as `stage_deadline` in `STAGE1_START.json`.
The original budget and timestamps are recorded separately in the committed
receipts. Use the macOS Python 3.12 environment and Apple Clang.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/sh1950_intake.py
~/eyeloop/venv/bin/python -B scripts/sh1950_run.py validate
~/eyeloop/venv/bin/python -B scripts/sh1950_run.py ladder
~/eyeloop/venv/bin/python -B scripts/sh1950_anatomy.py
```

The intake downloads only exact pinned public book bytes when no matching
local copy exists. It regenerates the four answers and eight original packet
JSONs, compares them byte for byte, and uses the recorded law seeds for the
eight matched alternate-law packets. The ladder uses two background workers
and 600 process CPU seconds per case. Exact exhaustion can finish a case
sooner. Search prefixes at a CPU cap may vary with build and timing.

The native binary, generated input and result files, and original/public
source hashes are recorded in the compact JSON receipts. The score selects
among exact witnesses by the step 1941 trigram table. It does not prune
physical keys. The code groups unanchored ordinary word labels and unobserved
reset names at complete mechanical keys, then counts their lifts. Only the
representative text from a fixed deterministic naming search is scored for
each mechanical key. The 30 exhaustive count toys and two fully withheld
existence toys reproduce from deterministic seeds.
