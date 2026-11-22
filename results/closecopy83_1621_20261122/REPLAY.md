# CLOSECOPY83 replay

Run from the repository root with at least 6 GiB free. The command runs the
sealed tiny suite and the same eight pilot pairs in one Python worker. Its
new receipt directory is ignored. The stage runner records a new clock
anchor for the replay. The synthetic plan and verdicts are otherwise
unchanged.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
import json
import os
import sys
import time
import ccc1621_run as run

run.WORK /= f"replay-{time.time_ns()}"
run.OUT = run.WORK / "receipts"
for directory in (run.OUT, run.WORK / "tmp", run.WORK / "cache"):
    directory.mkdir(parents=True)
(run.WORK.parent / ".gitignore").write_text("*\n")
os.environ["TMPDIR"] = str(run.WORK / "tmp")
os.environ["XDG_CACHE_HOME"] = str(run.WORK / "cache")
(run.WORK / "start.json").write_text(json.dumps({
    "start_utc": datetime.now(timezone.utc).isoformat(),
    "anchor_uptime": time.clock_gettime(time.CLOCK_UPTIME_RAW),
    "conservative_initial_seconds": 0,
}))
for stage in ("freeze", "tiny", "pilot"):
    sys.argv = ["ccc1621_run.py", stage]
    run.main()
print(run.OUT)
PY
```

The expected pilot receipt has eight feasible plants, eight feasible
controls, zero inferred arrows and a closed confirmation gate. Arrow
provenance is stored as ordered triples of start vertex, end vertex and
leaf tag. Vertices are body, before-emission clock and glyph. Leaf tags
are the index of the aligned run, carried state offset and observation
offset. Rebuild the run order from the pinned coordinate metadata with
`geometry()` and `panel_geometry()`. The tiny examples also embed their
run order.
