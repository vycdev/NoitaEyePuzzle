# Step 2122 reproduction

The development inputs are the opened P37 synthetic packets, the exact P31 and
2097 packet paths in their manifests, and the saved opening-tree geometry for
fresh synthetic generation. The stage receipts identify all paths and input
hashes. The scripts keep bulk output in this step's ignored generated directory.

On the Apple Silicon host, use the existing Python 3.12 environment with
NumPy, SciPy and PySAT. Step 0 configured the pinned CaDiCaL 2.1.3 source, ran
`make -j1` and built the LRAT-Trim checker with `clang -O3`. The rebuild
commands for the reader are in `ec2122_intake.py`. The native proof and
reader binaries used by cs2122-v1 are pinned in `CS2122_V1.json`.

Use a fresh scratch instance of the step for replay and set its awake-clock
origin to the replay start. The original commands ran in this order.

```sh
~/eyeloop/venv/bin/python -B scripts/ec2122_intake.py
~/eyeloop/venv/bin/python -B scripts/ec2122_diagnose.py diagnose
~/eyeloop/venv/bin/python -B scripts/ec2122_cause.py
~/eyeloop/venv/bin/python -B scripts/ec2122_pilot.py pilot
```

The historical protocol and output seals are immutable. Regenerate an individual
pilot sheet only in a new directory. After its answers have been released, take
the root from the retained evaluator, verify the named book pins and use
`ec2122_packets.sizes_for` and `sf2097_cases.draw` with the frozen alternate and
geometry rules. For a checked control, the proof receipt preserves all anchor
indices, formula and LRAT hashes and the checker log. Rebuild its formula with
`CribTransport`, apply those indices in order and use the frozen CaDiCaL and
checker options in `results/w4proof_2110_20261130/PREREG.json`. A timed replay
may encounter a different number of refinements before a cap.

P38 generation has a separate command that requires a recorded Stage 2 pass.
A P38 seal carries an unopened evaluator and no solve calls.
