# Reproduce the ROWDOM43 pilot

Use Apple Silicon macOS, the pinned Python 3.12 and PySAT runtime, and Apple clang++. The read-only input locations are the 1568 practice packets and opened answers in lane 3, plus the 1551 copy of the 1549 language assets and root exporter. Stage 0 copies the exact recorded sizes and hashes. See [the protocol](PLAN.md) for the window and clause definitions.

```sh
~/eyeloop/venv/bin/python -B - <<'PY_REPLAY'
from datetime import UTC, datetime
from pathlib import Path
import json, time

path = Path("results/rowdom43_1572_20261121/START.json")
start = json.loads(path.read_text())
start.update(monotonic=time.clock_gettime(time.CLOCK_UPTIME_RAW), utc=datetime.now(UTC).isoformat())
path.write_text(json.dumps(start, indent=2) + "\n")
PY_REPLAY
~/eyeloop/venv/bin/python -B scripts/rd1572_run.py stage0
~/eyeloop/venv/bin/python -B scripts/rd1572_run.py stage1
~/eyeloop/venv/bin/python -B scripts/rd1572_clause_toy.py
~/eyeloop/venv/bin/python -B scripts/rd1572_run.py stage2
```

Use a disposable checkout to keep the tracked receipts intact. The command resets the replay clock and keeps the 12,600-second awake cap. Stage 1 rebuilds the filter and records its new binary hash. Timing can vary with the other work on the Mac. The stage checks use the 1568 practice inputs, and all raw solver and domain output goes to `generated/rd1572/`.
