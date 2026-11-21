# Reproduce MOVEPIN83

Use the Apple Silicon macOS Python 3.12 environment at `~/eyeloop/venv`. Stage 0 checks the pinned native and Python solver dependencies from the ROWDOM43 receipt. It copies the allowlisted 43-card practice files from the checkout's `generated/rd1572`, the exact 83-card English packet, root and opened answer from lane 3's `generated/dt1568`, and the SHA-matched compact transport code from lane 1's tracked `scripts/ck1571_transport.py`. The lane 1 generated directory carries compact practice files and assets. Its frozen encoder lives at the tracked path recorded by step 1571. No prior search output is needed.

Use a disposable checkout with the pinned `generated/rd1572` inputs, no existing MOVEPIN83 scratch or receipts apart from `START.json` and `PLAN.md`, and the same read-only lane 1 and lane 3 sources. Reset only the disposable checkout's clock receipt, then run in one process.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import UTC, datetime
from pathlib import Path
import json, shutil, time

path = Path("results/movepin83_1575_20261121/START.json")
value = json.loads(path.read_text())
now = datetime.now(UTC).isoformat()
value.update(utc=now, recorded_utc=now,
             start_awake=time.clock_gettime(time.CLOCK_UPTIME_RAW),
             start_clock_method="replay clock", free_bytes=shutil.disk_usage(".").free)
path.write_text(json.dumps(value, indent=2) + "\n")
PY
~/eyeloop/venv/bin/python -B scripts/mp1575_run.py stage0 stage1 stage2 stage3
```

The timed child sees its practice packet, root, one oracle arm and the frozen encoder. The controller uses the full opened practice answer only to build or grade the supplied parts. Each run receipt pins the child snapshot before the controller's grading. The committed certificates contain only the first replay-valid key and text for certified arms. The full text and ciphertext in each practice packet are also sufficient to check any certificate independently with `ds1484_packets.replay` or `nm1399_run.physical`. Build and solve times may vary with machine load.
