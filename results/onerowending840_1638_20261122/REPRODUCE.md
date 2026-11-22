# Reproduce step 1638

Run on macOS with Apple Clang and the puzzle repository's Python 3.12
environment. The exact code, public source texts, archived case receipts,
scoring assets and authorized lane 1 input paths are in [FREEZE.json](FREEZE.json).
The archive requires the specifically pinned ignored files at their original
paths in the read-only lane 1 clone. The two fresh roots and their matched
shuffles regenerate from the source windows and seeds in the freeze.

Run in a disposable clone with an empty work directory and no previous
receipts. Leave this step's plan at its original path. Use the original script
paths so the stock selector can load its pinned guard table.

```sh
mkdir -p generated/ore1638 results/onerowending840_1638_20261122
printf '*\n' > generated/ore1638/.gitignore
export TMPDIR="$PWD/generated/ore1638"
export XDG_CACHE_HOME="$PWD/generated/ore1638/cache"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime

stamp = clock_gettime(CLOCK_UPTIME_RAW)
utc = datetime.now(timezone.utc).isoformat()
free = disk_usage(".").free
assert free >= 6 * (1 << 30)
path = Path("generated/ore1638/clock.json")
path.write_text(json.dumps(dict(start_utc=utc, start_awake=stamp, cap_seconds=7200,
                                anchor_disk_free_bytes=free), indent=2) + "\n")
PY
clang++ -std=c++17 -O3 -Wall -Wextra -pedantic -dynamiclib \
  scripts/ore1638_search.cpp -o generated/ore1638/sweep.dylib
~/eyeloop/venv/bin/python -B scripts/ore1638_run.py
```

To replay a compact witness, initialize each omitted move entry to its
own index. At each letter, emit from the specified floor reader, then
update by pulling each site's card from `(old + 1) mod 29`. Reset the
deck before each message. The independent checker instead places each
card at the inverse row destination after the rotation. The raw decision
pins include timing and can differ on a new run. Packet hashes, search
coverage, distinct text hashes, selector decisions and grades can be
compared directly on complete runs.
