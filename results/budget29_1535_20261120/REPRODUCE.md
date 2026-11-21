# Reproduce BUDGET29

The driver runs one worker at a time on macOS. Use the pinned Python 3.12.15 environment with python-sat 1.9.dev17 and NumPy 2.5.4. [Input hashes and archived commands](INPUTS.json) · [Driver](../../scripts/bg1535_run.py)

Use a reproduction checkout of the pre-run revision `59a96d0d2` with a copy of the driver and a fresh task directory. The driver expects the read-only step 1525/1528 and 1520 work areas in the sibling NoitaEyePuzzle-lane2 clone. It verifies the frozen E+P scripts, the native solver and Python binary, the scoring tables and the C1 files. It verifies the full original packet bytes before relocating the two score-table paths. It recreates the opened Finnish prefix input and runs the pinned root exporter because the opened export is absent. Both English miss roots and the matched shuffle use the exact archived root JSON bytes.

From the repository root, initialize the measured awake clock and run the driver.

```sh
mkdir -p generated/bg1535 results/budget29_1535_20261120
printf '*\n' > generated/bg1535/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import json
import shutil
import time

path = Path("results/budget29_1535_20261120/START.json")
with path.open("x") as stream:
    json.dump(dict(utc_start=datetime.now(timezone.utc).isoformat(),
                   awake_clock=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                   free_bytes_at_clock_sample=shutil.disk_usage(".").free,
                   hard_seconds=12600, worker_slots=1), stream)
PY
~/eyeloop/venv/bin/python -B scripts/bg1535_run.py
```

The historical CaDiCaL search seed is 1409 for all cases. The command retains its original 400-text limit, E+P arm, and 0.8-second gap between the inner deadline and the outer watchdog. The controller samples the unmodified solver's atomic snapshots at five-minute intervals and independently replays each witness. Use the solver's recorded conflicts and restarts when comparing throughput across runs. The elapsed cutoffs can admit different pool sizes under different machine loads.
