# Reproduce TIEPROP

Use Apple Clang and the loop’s Python 3.12 environment. The run uses one native child at a time and macOS `CLOCK_UPTIME_RAW` for the four-hour task limit. Run in a separate checkout with the exact step 1413 revealed practice inputs and the pinned 1393 language tables. Keep the original receipts when replaying. The live runner’s `current.json` is read for the stage checkpoints.

```sh
p=/Users/vycdev/eyeloop/venv/bin/python
mkdir -p generated/tp1417
"$p" -B - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
import time

path = Path('generated/tp1417/start.json')
with path.open('x') as out:
    json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),
                   awake_origin=time.clock_gettime(time.CLOCK_UPTIME_RAW)), out)
PY
"$p" -B scripts/tp1417_check.py b0
"$p" -B scripts/tp1417_check.py b1
"$p" -B scripts/tp1417_run.py freeze
# Commit and push the exact checks and protocol before either quarter-known arm.
"$p" -B scripts/tp1417_run.py pilot
"$p" -B scripts/tp1417_run.py main
```

The original run also held the archived revealed 1394 attempts under `generated/g38r1411/lb1394/` for the Finnish readability check during freeze. The three-eighths comparisons use the original certificate sets and the empty-tie comparison uses the frozen 5,000-record prefix. The pilot observer is rebuilt from the same revealed synthetic key and the exact runtime graph. Search counts at a time cap can vary with processor availability. [Frozen protocol](PROTOCOL.json).
