# TRACE38 replay

Use the Apple Silicon workspace and the Python 3.12 environment at
`~/eyeloop/venv/bin/python` listed in the run. The C++ builds use Apple
clang++ with `-O3 -std=c++17 -Wno-deprecated-declarations`. The recorded
commands build against the pinned step 1469 arm A source under
`generated/fe1469/build/`. The step 1477 packets under
`generated/f38_1477/`, archived 1474 en1 regression, inherited language
tables and proof executable must match the recorded pins. The opened
answer reader uses the named 1436 files in this clone and the already
graded 1438 archive in lane 3, read only. The native trace receives the
packets and supplied readers. The separate offline verifier receives the
planted key values and trace decisions after the native search.

For a replay use a separate local run directory and receipt directory,
with fresh clocks and outputs. Preserve all source pins.

```sh
~/eyeloop/venv/bin/python -B scripts/t38_1480_run.py stage0
~/eyeloop/venv/bin/python -B scripts/t38_1480_run.py stage1
```

The parity stop is 4,000 expansions. The main trace and each oracle rung
have 1,200 native awake seconds. Oracle searches stop on their first legal
certificate. The profile counts exclusive time within native expansions.
A node contributes to the position histogram of each of the nine messages,
so the nine per-message totals are marginal counts of the same expansions.
The observed time and the exact expansion count at a time cap depend on
system load. No solver receives the planted path during an answer-free run.

`BULK_MANIFEST.json` records the exact sizes and SHA-256 digests of the local
generated outputs, including the trace decisions, positions, certificates
and child reaps. Cache files are omitted. The initial cancelled trace pair
has upper-bound timings and last native RSS snapshots as recorded in
`TRACE_CONTROLLER_CORRECTION.json`; it is separate from the full traces.

When the predeclared trace rule finds a bottleneck on at least three cases,
publish the fixed ordering before launching the ten opened packets. These
commands use the same archived inputs, 1,200 s frontier and C1/C1-P code.

```sh
~/eyeloop/venv/bin/python -B scripts/t38_1480_fix.py
~/eyeloop/venv/bin/python -B scripts/t38_1480_run.py stage2
```
