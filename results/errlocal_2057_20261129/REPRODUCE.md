# Reproduce Step 2057

Use a separate macOS arm64 checkout of the freeze commit recorded in
`STAGE1.json`, Apple clang and Python 3.12 with NumPy and SciPy. The run uses
the public books and two language tables pinned in the step 2055
protocol. Stage 0 also uses the pinned step 2050 English practice answer from the sibling
`NoitaEyePuzzle` checkout. Generated material stays in this step's ignored
`generated/` tree.

To rerun the timing, set the start clock to the current UTC and
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` in `START.json` in the separate
checkout, preserving the three-hour limit. Run the stages in order.

```sh
"$HOME/eyeloop/venv/bin/python" -B scripts/ew2057_run.py stage0
"$HOME/eyeloop/venv/bin/python" -B scripts/ew2057_run.py stage1
"$HOME/eyeloop/venv/bin/python" -B scripts/ew2057_run.py stage2b
```

The committed pilot protocol supplies the source and build pins,
cohort, rankings, budgets and thresholds. The pilot verifies these pins
before making practice sheets. The rebuild must reproduce the pinned native
build hashes on the matching compiler toolchain. CPU timings and packet
deadlines are run-specific.

For a single retained solver packet, replace the fifth header field with a
future absolute `CLOCK_UPTIME_RAW` value. Send it to
`generated/build/ew2057-reader` on standard input with the step 2055
`generated/en.lm` and `generated/fi.lm` paths in that order. The initial deck
follows the header. The two lines after the nine bodies carry the supplied
space site and rank budget, then the pull permutation. The reader writes
witnesses to standard output and ranking receipts to standard error.
