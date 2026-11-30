# Reproduce step 2127 on synthetic sheets

Use the Apple Silicon Python 3.12 environment with PySAT, NumPy and SciPy. The
[build manifest](BUILDS.json) identifies the four native binaries, the frozen
warm-worker scripts, the copied range model sources and the backend. The
[2122 source audit](CS2122_SOURCE_AUDIT.json) checks the separate proof and
reader source closure. The archived inputs are the released EN3 and FI1
cases and certified keys named by the opened 2122 pilot grade. The only shared
geometry read is the published body lengths and fork layout, without glyphs.

Run in a fresh lane or isolated replay copy with an empty task results folder.
Copy the four verified binaries using the paths in the build manifest. The
preflight copies the sibling lane 3 worker and the sibling lane 1 model code
into task-local generated storage. Keep those siblings read-only. Set
`awake_start` in the new `START.json` from
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` and record the current UTC. The
four public books can be fetched again using the URLs and pins in the Stage 1
receipt. Use these entry points.

```sh
~/eyeloop/venv/bin/python -B scripts/ct2127_preflight.py
~/eyeloop/venv/bin/python -B scripts/ct2127_pools.py
~/eyeloop/venv/bin/python -B scripts/ct2127_run.py toys
~/eyeloop/venv/bin/python -B scripts/ct2127_run.py run
```

The retained pilot input file and protocol bypass any differences in
CPU-sensitive verdicts on another machine. For the original range sample, use
the IDs in each `RANGE-*.json` receipt and reconstruct the case from its pool
row and sheet. The receipt keeps the initially completed calls from before the
range sampling was balanced by sheet and edit type. Dispatch an individual
candidate by passing its case and cap to `ct2127_run.solve` with an empty
task-local directory and a measured awake deadline. Exact order, horizon,
support bounds and budget are recorded per attempt. For a checked
refutation, rebuild the formula with that attempt's range bounds and ordered
anchors, then run CaDiCaL with `--lrat --binary --seed=0` and LRAT-Trim with
`--forward`. The receipt records both hashes and the checker verdict. A cap
can change with machine load. Whole-sheet keys, if any, are preserved in
the output seal for direct physical replay.
