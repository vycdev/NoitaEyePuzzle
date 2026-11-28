# Replay step 2042

Use a disposable checkout of the pushed freeze `c9a6c4ce12e5a7a9cc0af6007bcada32c5815ebb` and the pinned Python and Apple Clang versions in `FREEZE.json`. Restore the two public Gutenberg files at the listed `books.*.raw.path` paths. Verify at least 6 GiB free before launching the compiler or a worker. The practice replay uses one worker and needs no Eye packet, previous practice sheets, or fits.

Run these commands from the replay checkout root. They replace the clock anchor only in that disposable checkout.

```sh
out=results/sharedcycle_2042_20261128
mkdir -p "$out/generated/tmp"
export TMPDIR="$PWD/$out/generated/tmp"
export XDG_CACHE_HOME="$TMPDIR" PYTHONDONTWRITEBYTECODE=1
df -h .
clang++ -O3 -Wall -Wextra -std=c++17 -dynamiclib scripts/sc2042_native.cpp \
  -o "$out/generated/sc2042_fit.dylib"
mv "$out/START.json" "$out/generated/recorded_START.json"
~/eyeloop/venv/bin/python -B - <<'PY'
import json
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

path = Path("results/sharedcycle_2042_20261128/START.json")
record = dict(utc=datetime.now(timezone.utc).isoformat(),
              awake_origin=clock_gettime(CLOCK_UPTIME_RAW), awake_limit_s=10800)
path.write_text(json.dumps(record) + "\n")
PY
df -h .
~/eyeloop/venv/bin/python -B scripts/sc2042_run.py development
df -h .
~/eyeloop/venv/bin/python -B scripts/sc2042_run.py pilot
```

Compare the cutoff, summaries, score rows and order hashes with the archived development and pilot receipts. CPU measurements and clock fields vary. For the correctness replay, move aside the disposable checkout’s `STAGE1.json` and `STAGE1_START.json` and run `~/eyeloop/venv/bin/python -B scripts/sc2042_run.py oracle`. The failed pilot closed the Eye stage in the original run. The Eye-stage command against the reproduced failed result records the same skip.
