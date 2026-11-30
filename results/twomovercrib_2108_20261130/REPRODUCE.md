# Reproduce the step 2108 practice run

Use the macOS Python 3.12 environment and the pinned PySAT backend. The
published geometry and the exact archive inputs are synthetic. The archived
2097 D2 packet and answer, 2097 and 2100 book files, and lane 3's recorded
2095 source build and public-book pins must be available at their existing
paths. Verify the source and digest records before using restored files.
The archived Clang build uses its original install-name path for the guard.

Run from a fresh replay clone or after restoring only the historical inputs.
The task's output directory must be new. The runner writes a four-hour awake
clock at start, rebuilds the archive, tests the two-mover join, freezes its
source bundle and naming model, and draws the opened sheets. Stage 2 launches
only after the supplied-move baseline passes.

```sh
cx2108_python=~/eyeloop/venv/bin/python
"$cx2108_python" -B scripts/cx2108_run.py
"$cx2108_python" -B scripts/cx2108_close.py
"$cx2108_python" -B scripts/build_research_map.py
node tests/test_research_map.cjs
```

A capped call leaves durable progress and a reaped CPU receipt. CPU-time
boundaries can change SAT search phases and the winning slice on replay.
The preserved draw amendment records the switch from book 79287 to book
76081 for FI2 after lexical generation failed. To match the two shortened
baseline relaunches, copy the compact `STAGE1_INTERRUPTED.json` into the
replay output directory before running. A clean launch otherwise uses all
1,200 CPU seconds for every case.
The generated bundle includes both exact support constraints, separate
plaintext-free worker packets, evaluator data for opened sheets and any
selected witness. See [freeze](CX2108_V1.json) and [file hashes](RETAINED.json).
