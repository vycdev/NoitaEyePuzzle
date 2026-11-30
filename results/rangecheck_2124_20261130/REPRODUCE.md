# Replay the Separator range check

Use a clean lane 3 checkout with lane 1 at the sibling path `NoitaEyePuzzle`
and the existing macOS Python 3.12 environment. The archived step 2103 source
files, launcher, guard and PySAT backend must match [the imported pins](IMPORTED.json).
The runner confirms the step 2089 arrays against the step 2093 ordered manifest.
The public book pins and exact opened control packet pins are in [the sheets](PILOT_SHEETS.json).

In an isolated replay, start with an empty step 2124 results directory and
recreate `START.json` with the current UTC, `time.clock_gettime(time.CLOCK_UPTIME_RAW)`
as `start_awake`, and `hard_awake_seconds: 12600`. Run the stages in order.

```sh
~/eyeloop/venv/bin/python -B scripts/rc2124_run.py stage0
~/eyeloop/venv/bin/python -B scripts/rc2124_run.py stage1
```

To replicate the original sample count across machine loads, use the retained
Stage 0 outputs and [freeze](FREEZE.json) with a fresh clock receipt, then start
at Stage 1. Redrawing the largest affordable sample uses the measured probe
throughput. CPU-cap and resource timings are macOS- and load-dependent.

Only a passing Stage 1 authorizes `stage2`. That entry point checks the pilot
and freeze before opening the original glyph file. It uses the same crib
sample and twelve independently seeded shuffles fixing body clocks 0–51.
The worker runs the frozen range algorithm and drops the internal witness
at the publication callback. Only range status and timing are stored.
