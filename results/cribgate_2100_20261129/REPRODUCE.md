# Reproducing synthetic gate P31

Use the pinned macOS Python 3.12 and PySAT build. Set up a fresh `START.json`
with UTC, `time.clock_gettime(time.CLOCK_UPTIME_RAW)` and the 14,400-second
awake limit. The intake first rebuilds both native files with the archived
Clang commands and checks their hashes. It reruns the entire archived D2
portfolio and makes a fresh known-key sheet. The prior synthetic D2 input
and evaluator record are named in the intake script. Published bank order
and cost references are in `EYE_PLAN_COST.json`.

```sh
p31_python=~/eyeloop/venv/bin/python
"$p31_python" -B scripts/cg2100_gate.py intake
"$p31_python" -B scripts/cg2100_ledger.py fold
"$p31_python" -B scripts/cg2100_gate.py freeze
```

Commit and push the protocol, its supporting receipts and pinned scripts.
`seal` checks publication before the first draw. Books, binary files, the
committed seed's preimage and the evaluator record live under this step's
ignored `generated/` directory. The public download URLs and book hashes
are in the freeze. With the original seed file, `seal` regenerates every
packet on a clean run. Generate and retain the evaluator file separately
from the directory the worker receives.

```sh
"$p31_python" -B scripts/cg2100_gate.py seal
```

Commit and push `P31_PACKETS.json` before running. `run` verifies the
packet hashes and checks the clock and free disk space. It runs two
independent cases at a time. Each case has one reader process. Its
unchanged portfolio records each size call and CPU charge in a journal.
A generous wall admission check accounts for a final case running by
itself and keeps a closeout reserve.

```sh
"$p31_python" -B scripts/cg2100_gate.py run
```

Commit and push `P31_OUTPUTS.json` before invoking the evaluator. The
report-only `diagnose` command reads existing journals only. Exact hashes
on time-based receipts can vary in a new replay.

```sh
"$p31_python" -B scripts/cg2100_gate.py grade
"$p31_python" -B scripts/cg2100_gate.py diagnose
```
