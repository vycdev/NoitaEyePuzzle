# Replay step 2128

Use Python 3.12 with the frozen PySAT backend on macOS. The sibling
`../NoitaEyePuzzle` supplies step 2103's pinned sources, launcher and memory
guard, step 2097's oracle, the archived 2089/2093 crib bank and geometry,
and step 980's bank forms. The step 2124 and 2125 receipts are local.
The frame-inside contract comes from the local step 2105 note and receipt.

In an isolated replay checkout with those same sibling inputs, start a new
step output directory, save the parameter [diff](VARIANTS.diff), and write
`START.json` with current UTC, the value of
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `start_awake`,
`hard_awake_seconds: 10800`, and `eye_closeout_reserve_seconds: 180`.
Download the six exact `books.*.download` URLs in [the freeze](FREEZE.json)
to their `file.path` locations and write each URL on one line in the
corresponding `.url` file. Compare the raw and normalized hashes with the
freeze. The seeds and source-form pins are in the same receipt.

Run the following with the pinned interpreter.

```sh
~/eyeloop/venv/bin/python -B scripts/bv2128_replay.py
~/eyeloop/venv/bin/python -B scripts/bv2128_run.py 0
~/eyeloop/venv/bin/python -B scripts/bv2128_run.py 1
~/eyeloop/venv/bin/python -B scripts/bv2128_run.py 2
```

The first three commands use synthetic glyphs, archived synthetic decisions,
bank patterns and published geometry. The final command verifies the new
control journal and opens exactly the pinned `data/derived/trigrams.csv`
when at least one variant qualifies. The step uses one helper process.
The worker publishes only a verdict, reason or size and timing. Its cap
is 30 worker CPU seconds per crib across both V1 intervals.

The Eye journal is `[zero-based frozen-order ordinal, verdict, worker CPU
seconds, detail]`. A refutation gives a reason. A survivor gives statuses
for the eligible sizes. Capped calls leave the eligible sizes unresolved.
The checkpoints preserve the first-500 screen and final totals. The
survivor file contains bank IDs and admitting or unresolved settings.
Synthetic sheet materials are ignored and pinned by `STAGE0.json` and
`PLANTS.json`. Local replay, book and worker files are under this step's
`generated/` directory.
