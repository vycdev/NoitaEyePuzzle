# Replay step 1976

Use macOS, Clang, and Python 3.12 with SciPy. Work in a separate checkout
when replaying and limit the solver to two workers. The exact synthetic input
allowlist, build hashes and budgets are in [FREEZE.json](FREEZE.json).
Development cases and books are from step 1950. For missing practice data,
follow the [1965 reproduction instructions](../spacefree_1965_20261127/REPRODUCE.md).
Step 1965's EN1 K12 input wire and JSON are required for the intake.

Use current UTC and the equivalent value from Python's
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` for `utc` and `start_awake` in
`START.json` in your replay checkout. Clear the replay checkout's matching
stage starts and results before dispatch, and use its own ignored
`generated/` directory for outputs.

```sh
python -B scripts/cc1976_run.py baseline
python -B scripts/cc1976_toys.py
```

These commands write new validation receipts. For timing under the original
freeze, restore the original `STAGE0.json` and `STAGE1.json` afterward.
The timed controller verifies the frozen pins and that the freeze is in
the history of origin main. If necessary, rebuild the binary with
`clang++ -std=c++20 -O3 -Wall -Wextra -Werror` using
`scripts/cc1976_v1.cpp` and the pinned output path. Different compilers
may produce different executable hashes.

```sh
python -B scripts/cc1976_run.py ladder
python -B scripts/cc1976_followup.py controls
python -B scripts/cc1976_followup.py fresh
python -B scripts/cc1976_followup.py near
```

Fresh cases require a control pass and a committed, pushed seed receipt.
The `draw` command generates that receipt for a newly authorized panel.
Case receipts pin exact wires, progress, status and witnesses. Decompress
a `.jsonl.gz` witness archive to reproduce its uncompressed digest.
Capped cases can visit different numbers of nodes. All searches use
synthetic practice data.
