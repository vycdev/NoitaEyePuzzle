# Replay the Eye opening bank screen

Use macOS, Python 3.12 and PySAT with the pinned backend, and a read-only sibling
lane 1 checkout at `../NoitaEyePuzzle`. The [freeze](FREEZE.json) pins the run
scripts, the [8,240-position permutation](BANK_ORDER.json), the inherited
sources, the bank and census manifests, and the two public book downloads.
Step 2124's sampler lists the bank index convention and exclusion hashes.
All 8,240 entries remain eligible.

For an isolated replay, start with an empty step 2125 results directory and
write `START.json` with current UTC, the value of
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `start_awake`, and fields
`hard_awake_seconds: 14400` and `eye_closeout_reserve_seconds: 2400`. Fetch the
two pinned book URLs to their recorded paths under `generated/books/`. Put
each download URL on one line in the corresponding `pgNNNNN.url` file. Run:

```sh
~/eyeloop/venv/bin/python -B scripts/eb2125_protocol.py
~/eyeloop/venv/bin/python -B scripts/eb2125_replay.py
~/eyeloop/venv/bin/python -B scripts/eb2125_run.py all
```

The toy audit compares with the archived legal-key sets. The batch
qualification replays every refuted pilot bank call and both arms of the
five-crib probe. It checks the verdict, opening contradiction and proof horizon.
The guarded workers get one 30 CPU-second timer per crib. The practice stage
draws its bank entries only after the freeze, and replays each synthetic sheet
against the known practice key.

The Eye stage checks the practice receipt before opening the published glyph
file. Its journal schema is `[zero-based permutation position, outcome, worker
CPU seconds, detail]`. Detail is a proof category for refutations or a
per-size status map for survivors. The checkpoint records the first missing
ordinal and any later completed positions. A time-limited continuation
uses the same freeze, order, Eye source pin, practice receipt and journal,
with the next run's authorized awake deadline. CPU caps leave every size
unresolved in that call. The survivor list contains only bank, ID and
per-size status.
