# Reproduction

Use this commit in a disposable checkout with the named step 1605 opened files, original native library, language tables and other pins in the preflight receipt. The four synthetic roots are those already released and graded by step 1605. Leave any other answer files closed. The archived file paths in the pins are relative to the checkout except for the Mac venv library. Run with the pinned Python, NumPy and python-sat versions and the OR-Tools version in the freeze receipt. No source downloads or packet generation are required.

Archive this step's tracked JSON receipts away from the disposable checkout before replaying the runner, which writes new receipts under the same names and refuses to overwrite an existing stage start. Create a clean ignored run tree and fresh time anchor.

```sh
mkdir -p generated/ea1615/{tmp,cache,inputs,outputs,logs}
printf '*\n' > generated/ea1615/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import UTC, datetime
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime

now = datetime.now(UTC).isoformat()
data = dict(start_utc=now, sampled_utc=now, start_awake=clock_gettime(CLOCK_UPTIME_RAW),
            start_disk_free_bytes=disk_usage(".").free, limit_seconds=7200)
with Path("generated/ea1615/START.json").open("x") as f:
    json.dump(data, f, indent=2)
PY
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 \
  TMPDIR="$PWD/generated/ea1615/tmp" XDG_CACHE_HOME="$PWD/generated/ea1615/cache" \
  ~/eyeloop/venv/bin/python -B scripts/ea1615_run.py
```

The exact allocation result is deterministic when both proofs finish. The frozen search caps use awake time, so completion and CPU time may vary with shared machine load. The retained file manifest names the raw inputs and outputs needed for later replay or comparison. The preflight source check uses the committed step 1613 reference `949e6ec8a`.
