# Step 2053 reproduction

Start in the repository root with Python 3.12, NumPy, SciPy and Apple Clang. Use the named Step 2000 synthetic files under `/Users/vycdev/code/NoitaEyePuzzle-lane3/results/cipheronly_2000_20261128/generated/`. `PROTOCOL.json` fixes the run rules. `PROTOCOL.json` also pins the language models. `STAGE0.json` records the synthetic archive hash, toy draws, rank draw swaps and exact-reader metrics. `RETAINED.json` pins the local builds and packets.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
work="$PWD/results/deckbasin_2053_20261129/generated"
archive="/Users/vycdev/code/NoitaEyePuzzle-lane3/results/cipheronly_2000_20261128/generated"
export TMPDIR="$work/tmp" TMP="$work/tmp" TEMP="$work/tmp" XDG_CACHE_HOME="$work/cache"
mkdir -p "$work/build" "$work/archive" "$TMPDIR" "$XDG_CACHE_HOME"
clang++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/co2000_v1.cpp -o "$work/build/co2000-v1"
python scripts/ld2053_run.py build
```

For a replay, set a new measured awake epoch in a disposable clone's `START.json`. Generate the search packets from the first two lines and nine body records of the archived `stage1/solver/en2.in`. Preserve its seed, advance and physical deck for the 600 CPU-second `co2000-v1` run. For `ld2053-v1`, set the header to `search 16 <same seed> 300 <awake deadline>` and take glyph `physical[(advance * i) % 83]` at each reset position `i`. Set both packet deadlines with `CLOCK_UPTIME_RAW`. Run each build with the pinned `en.lm`, sending its retained packet to stdin and recording stdout as `generated/archive/en2.out` and `generated/archive/true-start.out` respectively. CPU-based cooling can change the proposal sequence on a new run.

`python scripts/ld2053_run.py stage0` checks both outputs, replays the archived key with the rebuilt reader, regenerates the two seeded toys and compares the 40 ranked deck starts. `python scripts/ld2053_run.py retention` pins the ignored outputs. A passing `STAGE0.json` is required by the pilot command.
