# Step 2083 receipts and reproduction

The three `scripts/fd2083_*.py` files implement the counter, generator and run. `PROTOCOL.json` pins the exact code, public Gutenberg source bytes, archived aggregate receipts, geometry and seeds. The stats were frozen before generating any checks or pilot draws. Stem labels in the pilot manifests reconstruct the RNG namespace as `pilot/{model}/{language}/{index}`. The source offsets are relative to the middle half of each normalized Gutenberg body. The CSV files contain digests and counts for all 720 sheets in the pilot. Opportunities per depth and window are fixed by the common geometry. No synthetic text or key dumps are required for replay.

Run the commands below from a disposable reproduction checkout with Python 3.12 and the pinned python-sat version. Set aside this task's committed result files in that checkout so that the runner can create new receipts. Keep the other tasks' pinned inputs in place. The source files are the public Gutenberg editions specified in the protocol. Their already available bytes were used directly.

```sh
PYTHONDONTWRITEBYTECODE=1 ~/eyeloop/venv/bin/python - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

out = Path('results/forkdepth_2083_20261129')
out.mkdir(parents=True, exist_ok=True)
with (out / 'START.json').open('x') as f:
    json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),
                   start_awake=clock_gettime(CLOCK_UPTIME_RAW),
                   hard_awake_seconds=7200,
                   stage_caps_seconds=[1500, 2400, 600, 900, 1200]), f)
PY
PYTHONDONTWRITEBYTECODE=1 ~/eyeloop/venv/bin/python scripts/fd2083_run.py audit
PYTHONDONTWRITEBYTECODE=1 ~/eyeloop/venv/bin/python scripts/fd2083_run.py pilot
```

The expected terminal results are `STAGE0 PASS` and `STAGE1 UNPOWERED`. Compare the pilot CSV hashes to `STAGE1.json`. The failed gate closed both subsequent research stages. The historical Eye-count replay is in `STAGE0.json`. No fresh reference manifest, Eye input receipt or Eye shuffle output was created. The task's ignored temporary directory was empty at closeout. The retained source and compact receipts suffice to rerun the checks and pilot.
