# Reproduce step 2084

Use macOS arm64, Apple clang, and Python 3.12 with the repository practice dependencies. Keep working files in this step's ignored `generated/` directory.

The ceiling uses the sixteen previously opened step 2077 plants from its `STAGE1.json` and `STAGE2.json` receipts. The controller verifies their evaluator and wire packet hashes. It reuses the two step 2066 language model files from step 2077's `ARCHIVE_REBUILD.json`. For new plants it uses the unmodified `tm2073_sheets.py` generator with the four pinned public books and the step 2068 geometry. The rebuilt archived reader includes `dr2012_v1.cpp`. Its original step 2012 ignored directory was absent in this clone, and the pinned step 2077 assets sufficed.

In a separate checkout with a fresh step result directory, create `START.json` with the current UTC time, the current `time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `start_awake`, `hard_awake_s` of 12600 and `closeout_reserve_s` of 180. Then run the stages in order.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
python -B scripts/tm2084_run.py intake
python -B scripts/tm2084_run.py ceiling
python -B scripts/tm2084_diagnose.py
python -B scripts/tm2084_stages.py development
```

Only a passing development receipt allows the fresh pilot. Only a passing pilot allows P25.

```sh
python -B scripts/tm2084_stages.py pilot
python -B scripts/tm2084_stages.py gate
```

A completed P25 also permits `python -B scripts/tm2084_stages.py third` if enough measured awake time remains.

The first wire row carries mode, advance, search seed, CPU cap and awake deadline. The next row gives the physical deck. Nine length-prefixed rows give the glyphs. The ceiling appends the space site and extra site. Except for the intake audit, no mode receives any named plaintext. Reuse a retained wire with a future local awake deadline for a timed replay. The named full witness is independently decoded and re-encrypted as nine complete bodies. Timing-sensitive row proposals can differ on a repeat using the same binary and seed.

`SOLVER_FREEZE.json` pins the native build, its sources and the score. The first fresh draw requires an additional protocol freeze covering seeds, framing, controls, budget and scoring. The evaluator holds each fresh root and its answers in memory through the output seal. An incomplete fresh batch remains ungraded. Pins for the retained step outputs are in `RETAINED.json`.
