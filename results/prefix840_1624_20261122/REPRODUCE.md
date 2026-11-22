# Reproduce the opened 840-letter run

Use the pinned Mac venv and the step 1605 and 1615 files named in the
step 1619 freeze and this run's receipts. The opened answers keep their
original archive path. The launcher never needs the unopened step 1609
or 1581 packets.

In a disposable checkout with those local inputs, move this run's JSON
receipts aside while leaving its plan in place. Set a new clock anchor
and use a fresh ignored work directory.

```sh
mkdir -p generated/rung1624/{tmp,cache,logs,outputs,inputs,eval}
printf '*\n' > generated/rung1624/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import UTC, datetime
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime

free = disk_usage(".").free
assert free >= 6 * (1 << 30)
now = datetime.now(UTC).isoformat()
with Path("results/prefix840_1624_20261122/START.json").open("x") as f:
    json.dump(dict(utc=now, sampled_utc=now, start_awake=clock_gettime(CLOCK_UPTIME_RAW),
                   hard_awake_seconds=14400, start_disk_free_bytes=free), f, indent=2)
PY
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 \
  TMPDIR="$PWD/generated/rung1624/tmp" TMP="$PWD/generated/rung1624/tmp" \
  TEMP="$PWD/generated/rung1624/tmp" XDG_CACHE_HOME="$PWD/generated/rung1624/cache" \
  PYTHONPYCACHEPREFIX="$PWD/generated/rung1624/cache/pyc" \
  ~/eyeloop/venv/bin/python -B scripts/rung1624_run.py
```

The same mask and seeds reproduce the frozen packets and matched shuffles.
Timed searches can stop at different points under different machine loads.
For a certificate, reconstruct each move row as `[0, …, 28]` with the listed
destination entries replaced by their corresponding old indices. Start each
body with the recorded reset deck, emit at the known floor site, and update
by pulling from `(old + 1) mod 29`. The frozen ciphertext and the key
determine the text. Regenerating all nine ciphertexts independently checks
the certificate. Grade receipt body and position indices start at zero.
