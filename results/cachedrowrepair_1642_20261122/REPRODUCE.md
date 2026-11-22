# Reproduce step 1642

Use a clean Mac checkout, Apple Clang and the repository's Python 3.12
environment. The pinned public sources must be available in the paths
listed in [FREEZE.json](FREEZE.json). The four pinned score tables and
any attempted FI1 archive inputs are read only from the exact lane 1
paths. The archived packet branch checks its trigger before accessing
its inputs.

```sh
mkdir -p generated/cachedrowrepair1642
printf '*\n' > generated/cachedrowrepair1642/.gitignore
export TMPDIR="$PWD/generated/cachedrowrepair1642"
export XDG_CACHE_HOME="$TMPDIR/cache"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime
import json

stamp = clock_gettime(CLOCK_UPTIME_RAW)
utc = datetime.now(timezone.utc).isoformat()
free = disk_usage(".").free
assert free >= 6 * (1 << 30)
Path("generated/cachedrowrepair1642/clock.json").write_text(json.dumps(
    dict(start_utc=utc, start_awake=stamp, cap_seconds=7200,
         anchor_disk_free_bytes=free), indent=2) + "\n")
PY
clang++ -std=c++17 -O3 -Wall -Wextra -pedantic -dynamiclib \
  scripts/ore1638_search.cpp -o generated/cachedrowrepair1642/sweep.dylib
~/eyeloop/venv/bin/python -B scripts/cr1642_bench.py trace
~/eyeloop/venv/bin/python -B scripts/cr1642_bench.py benchmark
~/eyeloop/venv/bin/python -B scripts/cr1642_run.py
```

Compare the requests, native record stream pins, pool digests, counts,
selector decisions and grades across complete reruns. Timing and pins
of timed output files vary by run. The controller refuses to overwrite a
packet's existing output. The compact witness stores the reset and
the moved entries of each row. Fill omitted entries with their own
indices, reset for every body, emit from the specified reader and then
pull the card for each site from `(old + 1) mod 29`. The independent
checker pushes each rotated card to its inverse row destination.

For the retrospective FI1 accuracy audit, compare the weak body from
each row of `FI1-plant-output.hits` with the pinned answer and add the
accuracy of the eight fixed bodies. The sole exact text is the rank-one
hash in the sealed top 20. Independently replay its compact witness
from [CLOSEOUT.json](CLOSEOUT.json) to check all nine bodies.
