# Reproduce the step 2103 synthetic pilot

Use the owner's macOS Python 3.12 environment, Clang, and the PySAT
extension pinned by the build receipt. Start with the opened step 2100
and 2097 synthetic artifacts named in the receipts. Keep the prior
artifacts read-only. Start a fresh results directory with a new
`START.json` containing the current UTC, the Mac's
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `start_awake`, and the
14,400-second awake limit. This run's clock is kept in its original receipt.

```sh
tg2103_python=~/eyeloop/venv/bin/python
"$tg2103_python" -B scripts/tg2103_run.py stage0
"$tg2103_python" -B scripts/tg2103_pilot.py freeze
"$tg2103_python" -B scripts/tg2103_audit.py
```

Stage 0 recompiles both native files, checks the archived dependency
hashes, replays the opened EN2 packet, and draws a separate known-key
sheet from the pinned step 2089 intake source. The fresh round trip
uses the seed in the source and the retained receipt. Stage 1 checks the
frozen wrapper and all four archived controls, audits the same 12 toy
cases against brute force, and checks all eight opened true cribs. A
single range call uses the frozen 30 CPU-second cap. Its actual child
CPU is charged to the same 2,400-second budget as the existing
portfolio. The range CPU receipt appears in the portfolio journal
without a fixed-size arm.

The stage receipts identify the reused, opened inputs and the retained
task-local builds and journals. Replay in a fresh task directory because
the original receipts bind elapsed-time-dependent slices and outputs.
No original puzzle data is needed.
