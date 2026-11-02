# Step875 reproduction

Run from `/Users/vycdev/code/NoitaEyePuzzle-lane2` with the owner Python.
All temporary/cache/bulk writes are in this task's ignored `generated/`.
The files use the recorded seed namespace875 and fixed settings in PROTOCOL.json.
Start/deadline are historical clock pins: a reproduction needs a new explicitly
recorded clock start; changing that clock does not change any draw.

The source/map/key/observer code is task-owned, adapted from871 and its prior
dependencies as REUSE.json records. The public corpus bundle and Node's pinned
public machine vendor are read-only in lane1 at the paths in CONTROLS.json.
Old871 census rows used for reselection live in this clone's ignored generated
folder; INPUTS.json authenticates exactly those files. No raw Eye input is used.

Compile the native helpers (one at a time), explicitly pinning compiler temps:

```sh
mkdir -p results/source_returns_20261102/generated/tmp results/source_returns_20261102/generated/cache
export TMPDIR="$PWD/results/source_returns_20261102/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/source_returns_20261102/generated/cache"
clang++ -O3 -std=c++17 -shared -fPIC results/source_returns_20261102/detector875.cpp results/source_returns_20261102/independent875.cpp -o results/source_returns_20261102/generated/observe875.dylib
clang++ -O3 -std=c++17 -shared -fPIC results/source_returns_20261102/source_native875.cpp -o results/source_returns_20261102/generated/source875.dylib
clang++ -O3 -std=c++17 -shared -fPIC results/source_returns_20261102/census_native875.cpp -o results/source_returns_20261102/generated/census875.dylib
```

For a fresh output directory, run the stages serially:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/source_returns_20261102/entry875.py protocol875.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/source_returns_20261102/entry875.py stage1_875.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/source_returns_20261102/entry875.py source_census875.py ties
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/source_returns_20261102/entry875.py source_census875.py revisions
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/source_returns_20261102/entry875.py driver875.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/source_returns_20261102/entry875.py report875.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/source_returns_20261102/entry875.py deliver875.py
```

Driver executes controls,128-per-cell pilot,1,000 whole-rule forecasts, and both
mains only if the power gate passes. It uses one Python process and at most one
single-thread Node numerical worker. It then separately recounts saved packets,
decodes every physical packet, checks law/REAL key pairing, and rebuilds all
machine verdict tables. Main stage limits are45 minutes each. It never launches
the game or fits an Eye key. Nulls use the actual unchanged759 channel.

`FINAL.json` contains every requested pooled and language-split statistic;
`FINAL_TABLES.md` is a compact table. `ANATOMY.json` and `LAWS.json` exist only
if the power gate authorizes main. Under UNPOWERED, FINAL uses clearly marked
pilot rows. `OLD_RECOUNT.json`, `FRESH_MAP.json`, `TIE_CENSUS.json`, and
`REVISION_CENSUS.json` provide the source-only evidence. The generated manifest
authenticates full source rows, packet/key/ciphertext rows, native libraries and
logs without committing bulk or executables.
