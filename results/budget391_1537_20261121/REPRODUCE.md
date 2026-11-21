# Reproduce BUDGET391

Use macOS and the pinned environment at `~/eyeloop/venv/bin/python`. The [input manifest](INPUTS.json) identifies the exact step 1535 controller, Python and CaDiCaL binaries, C1 dependencies, score tables, opened answers, and archived step 1528 root. Step 1528's answer for EN1 can be regenerated from the committed answer digest, the retained evaluator seeds and the pinned source body. The [step 1535 recipe](../budget29_1535_20261120/REPRODUCE.md) documents how to regenerate its retained inputs if needed.

From the repository root, after saving this run's receipts, use an empty task directory and a fresh clock sample. The runner expects the read-only sibling lane-2 archives and the step 1535 artifacts at the paths in the manifest. It copies their inputs to the task directory, verifies them, and writes only task-local outputs. The command for each solver child is recorded in its launch receipt.

```sh
mkdir -p generated/bg1537 results/budget391_1537_20261121
printf '*\n' > generated/bg1537/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

now = datetime.now(timezone.utc).isoformat()
path = Path("results/budget391_1537_20261121/START.json")
with path.open("x") as stream:
    json.dump(dict(utc_start=now, conservative_start=now,
                   awake_clock=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                   free_bytes_at_clock_sample=shutil.disk_usage(".").free,
                   hard_seconds=12600, worker_slots=1), stream, indent=2)
PY
~/eyeloop/venv/bin/python -B scripts/bg1537_run.py
~/eyeloop/venv/bin/python -B scripts/bg1537_audit.py
```

The [plan](PLAN.md) specifies the cap, collection cutoff, C1 rule and both new seeds. The EN1 control uses the original shuffle function with seed 1537002. Its unchanged prefix is checked against the byte-pinned original exporter input, so it uses the same root domains. Seed 1537 is applied at the original engine's CaDiCaL seed setting by [the launcher](../../scripts/bg1537_seed.py). Machine load can change the count of search steps and eligible certificates at an awake-time cutoff. [Retained hashes](BULK_MANIFEST.json) identify this run's exact outputs and witnesses.
