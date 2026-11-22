# Reproduction

Use a separate checkout of this commit with the opened step 1605 files named in the receipts, the pinned language tables and native solver library, and the same macOS Python environment. The replay uses the already generated synthetic packets and needs no source downloads. Store test files in the new checkout. The runner creates receipts in this directory and refuses to overwrite the archived stage start, so remove only the step 1613 JSON receipts from the disposable checkout before running.

```bash
mkdir -p generated/ca1613
printf '*\n' > generated/ca1613/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import UTC, datetime
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime
work = Path("generated/ca1613")
now = datetime.now(UTC).isoformat()
data = dict(start_utc=now, checkpoint_utc=now, awake_start=clock_gettime(CLOCK_UPTIME_RAW),
            disk_free_bytes=disk_usage(work).free, limit_seconds=7200)
with (work / "START.json").open("x") as output:
    json.dump(data, output)
PY
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 \
  ~/eyeloop/venv/bin/python -B scripts/ca1613_run.py
```

The per-root cut vectors and their coverage are deterministic. Awake timings and whether a search fits its time cap can vary with machine load.
