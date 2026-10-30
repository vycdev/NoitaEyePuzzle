Use `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12; numpy/scipy) and Node,
one serial worker, numerical pools 1, `PYTHONDONTWRITEBYTECODE=1`, and set TMPDIR
to this directory's ignored `generated/tmp`. No dependency installation is needed.
All outputs are task-owned. Never execute a historical main routine.

Historical packet paths and authenticated hashes are in STAGE1.json. The exact
nine public books, paths and SHA256 pins are in FACTORY_CONTROLS.json. They are
read in lane 1 by default; `NOITA_DATA_ROOT` may name a read-only root containing
those exact book copies. Source/key functions are extracted only from exact
named public definition files; their hashes are frozen in PROTOCOL.json.

Run in a clean copy of this task directory with empty ignored generated storage;
the programs deliberately refuse to overwrite packet streams. The research
deadline guards anchor the original run, so a later replay must use the separately
provided deterministic `replay371.cjs`, which does not generate a new study.

Reproduction sequence, executed serially from repository root:

```
python results/run13_offset_floor_theory_20261030/anatomy371.py
node --single-threaded --v8-pool-size=1 results/run13_offset_floor_theory_20261030/control371.cjs
clang++ -O2 -std=c++17 -c results/run13_offset_floor_theory_20261030/toys371.cpp -o results/run13_offset_floor_theory_20261030/generated/toys371.o
clang++ results/run13_offset_floor_theory_20261030/generated/toys371.o -o results/run13_offset_floor_theory_20261030/generated/toys371
results/run13_offset_floor_theory_20261030/generated/toys371 > results/run13_offset_floor_theory_20261030/TOYS.json
python results/run13_offset_floor_theory_20261030/theory371.py
# PROTOCOL.json commits the single law, seeds, rules and code hashes.
node --single-threaded --v8-pool-size=1 results/run13_offset_floor_theory_20261030/worker371.cjs instruments
python results/run13_offset_floor_theory_20261030/score371.py instruments
node --single-threaded --v8-pool-size=1 results/run13_offset_floor_theory_20261030/worker371.cjs forecast
python results/run13_offset_floor_theory_20261030/score371.py forecast
python results/run13_offset_floor_theory_20261030/nullbound371.py
# FORECAST_SEAL.json precedes pilot generation.
node --single-threaded --v8-pool-size=1 results/run13_offset_floor_theory_20261030/worker371.cjs pilot
python results/run13_offset_floor_theory_20261030/score371.py pilot
# PILOT_STOP: main is forbidden by the frozen gate and was NOT RUN.
node --single-threaded --v8-pool-size=1 results/run13_offset_floor_theory_20261030/replay371.cjs
python results/run13_offset_floor_theory_20261030/finalize371.py
```

The two development control failures and the pre-forecast amendment are retained
in DEVELOPMENT_FAILURES.json and the protocol. They did not change the source
law, keys, numerical thresholds or pilot/main settings. The forecast is numerical
integration of exact conditional predictions under fresh TC8 keys, not an exact
closed-form population probability. All scientific packets and detailed per-tick
receipts remain ignored and are size/SHA256 pinned in GENERATED_MANIFEST.json.
