# Reproduce step 1965

Use macOS, Apple Clang, and the puzzle Python 3.12 environment with SciPy.
Run from the repository root in a disposable checkout. The exact input
allowlist and solver hashes are in [FREEZE.json](FREEZE.json). Inputs are
synthetic step 1950 and 1958 packets, the step 1941 practice framing and
generator, and four pinned public book copies. Restore absent inputs using
the [step 1958 instructions](../bankcrib_1958_20261127/REPRODUCE.md) and the
reproduction links there.

For a fresh replay use the current UTC and `CLOCK_UPTIME_RAW` in a copy of
`START.json`. Remove only the replay checkout's matching `STAGE*_START.json`,
case receipts, and generated case directories. For timed stages retain the
pushed freeze and original validation receipt. The controller checks Git
ancestry and the binary hash before it dispatches a timed case.

```sh
~/eyeloop/venv/bin/python -B scripts/sf1965_run.py baseline
~/eyeloop/venv/bin/python -B scripts/sf1965_toys.py
~/eyeloop/venv/bin/python -B scripts/sf1965_run.py ladder
~/eyeloop/venv/bin/python -B scripts/sf1965_run.py controls
~/eyeloop/venv/bin/python -B scripts/sf1965_fresh_1941.py
~/eyeloop/venv/bin/python -B scripts/sf1965_near.py
```

Run the fresh stage only after a control pass and with the committed
`FRESH_SEEDS.json` and the pushed
[generator correction](FRESH_GENERATOR_CORRECTION.json). The original
`sf1965_fresh.py draw` subcommand draws a new cohort and requires a seed
commit and push before generation. Skip gated stages per the checkpoint.
The solver uses the compile flags in `sh1950_run.COMPILE`.
Keep temp, binaries, packets, and witnesses under this task's ignored
`generated/` directory. Rebuild the binary there with
`clang++ -std=c++20 -O3 -Wall -Wextra -Werror scripts/sf1965_v1.cpp -o
results/spacefree_1965_20261127/generated/sf1965-v1` if missing.

The case receipts pin each solver packet, raw witness stream, status and
progress log. When the raw witness stream has a gzip pin, decompress the
indicated archive to reproduce the raw stream and digest. Exhausted searches
have deterministic counts, while capped runs may visit different numbers of
nodes. Timings are native process CPU seconds and the hard deadline uses the
measured awake clock. The wrong-opening generator ranks variants by
opening-tree compatibility and uses deterministic seeded ties. The exact
stage 5 edit coordinates are in `NEAR_PLAN.json`.
