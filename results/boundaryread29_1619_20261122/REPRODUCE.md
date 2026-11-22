# Reproduction

Use this commit in a disposable checkout with the exact opened 1605 paths, 1615 standard exports and 1605 local solver assets named in [FREEZE.json](FREEZE.json). Use the pinned Mac venv versions and leave the source directories read-only. The four previously released synthetic answers are the only answer files the runner uses. Their archived path retains the original directory label.

Move this step's tracked JSON receipts aside in the disposable checkout and create a new ignored run tree. The runner refuses to replace an existing start receipt. Keep the tracked plan in place.

```sh
mkdir -p generated/br1619/{tmp,cache,inputs,outputs,logs}
printf '*\n' > generated/br1619/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import UTC, datetime
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime

now = datetime.now(UTC).isoformat()
with Path('generated/br1619/START.json').open('x') as f:
    json.dump(dict(start_utc=now, sampled_utc=now, start_awake=clock_gettime(CLOCK_UPTIME_RAW),
                   start_disk_free_bytes=disk_usage('.').free, limit_seconds=14400), f, indent=2)
PY
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 \
  TMPDIR="$PWD/generated/br1619/tmp" XDG_CACHE_HOME="$PWD/generated/br1619/cache" \
  ~/eyeloop/venv/bin/python -B scripts/br1619_run.py
```

The runner rebuilds the boundary sidecars and matched shuffles from the pinned standard exports, background coordinates and recorded seeds. The timed searches may reach different points under a different shared machine load. The finite key-set comparisons and fixed-key replay are independent of those search limits.

A compact key in an arm receipt consists of `reset` and `displaced_rows`. Rebuild each move row as `[0, …, 28]` with the listed destination entries replaced by their corresponding old indices. Apply the standard move after each read by pulling from `(old + 1) mod 29`. To recover a certificate's letters, replay the matching frozen full ciphertext using the key and floor reader sites, then regenerate the ciphertext and compare every position. Compare the reconstructed letters with the released answer and the residual coordinates in the grade. Prefix keys use the matching cropped ciphertext and the 770 known letters.
