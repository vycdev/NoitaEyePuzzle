# Reproduce SEEDVARY29

Run on an Apple Silicon Mac with the pinned Python and PySAT extension in [INPUTS.json](INPUTS.json). The test uses only the named opened synthetic practice packets. Keep the step 1540 solver and input archive in place, including its absolute score-table paths. Use the read-only source pins in INPUTS from steps 1525/1528, 1530, 1535, 1537 and 1540. The 4 GiB RSS watchdog, one-thread children and 6 GiB disk floor apply in reproduction.

In a reproduction checkout or fresh task directory, replace START.json with a new clock sample. The campaign uses the original plan and caps. Preserve the historical receipts separately so the campaign can write fresh ones.

```sh
mkdir -p generated/sv1541/{cache,tmp} results/seedvary29_1541_20261121
printf '*\n' > generated/sv1541/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import json
import shutil
import time

out = Path("results/seedvary29_1541_20261121/START.json")
out.write_text(json.dumps(dict(
    start_utc=datetime.now(timezone.utc).isoformat(),
    awake_clock=time.clock_gettime(time.CLOCK_UPTIME_RAW),
    recorded_free_bytes=shutil.disk_usage(".").free,
    awake_cap_s=14400, worker_slots=2, step=1541, lane=2), indent=2) + "\n")
PY
~/eyeloop/venv/bin/python -B scripts/sv1541_preflight.py || \
    ~/eyeloop/venv/bin/python -B scripts/sv1541_preflight.py retry-timed-controls
~/eyeloop/venv/bin/python -B scripts/sv1541_preflight.py fixed-mapping
~/eyeloop/venv/bin/python -B scripts/sv1541_campaign.py
```

The campaign checks that [PLAN.md](PLAN.md) has reached `origin/main`. Variant IDs are fixed by the plan. The renumbering adapter uses NumPy PCG64 to permute variables 2 through the maximum, then to permute the clause indices. Variable 1 is the signed Boolean constant in the E+P encoding. The adapter maps subsequent blocking clauses and assumptions into the same numbering and translates solver values, fixed signs and propagated literals back to logical IDs. Native random shuffle keeps the original IDs. [Adapter](../../scripts/sv1541_diversifier.py) · [Worker](../../scripts/sv1541_worker.py)

Each raw snapshot retains full practice witnesses. Run output includes the matching launch and timing receipts, phase pin, and capacity counters sampled after calls 1 and 16 and at the first calls crossing 60, 300 and 600 seconds where applicable. The frozen engine's own final snapshot includes its last search counters and certificate times. C1 is applied to the sealed certificates by the same functions as step 1540.

For another opened or sealed practice packet, the worker can take a separately pinned engine directory through `SV1541_FROZEN_ENGINE_DIR`. Use the supervising job shape in `sv1541_support.worker`, supplying the packet, root and variant ID along with outer and inner deadlines. The worker receives no answer or grade during search.
