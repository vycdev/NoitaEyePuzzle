# Reproduce the step 1802 controls

The freeze is commit `cda540e052bdf61e797a512ec8b72bfedd7964f3`. The runner uses Python 3.12, clang++, four pinned public books from step 1775 and the public opening tree from step 1761. If a pinned book is absent locally, the runner restores the recorded public edition into this step's ignored directory and verifies it. The compiled library is also rebuildable there.

From the repository root, replay the synthetic pilot without reading the Eye input or changing the recorded receipts.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import json
from unittest.mock import patch

import nd1802_run as run

run.environment(run.WORK / "tmp")
run.require_freeze()
run.build()
with patch.object(run, "started", return_value={
    "start_awake": run.awake(),
    "awake_limit_seconds": 9000,
}):
    replay = run.pilot()
recorded = run.read(run.OUT / "PILOT.json")
assert json.loads(json.dumps(replay)) == recorded["cases"]
print("Synthetic pilot replay agrees in all 80 cases.")
PY
```

`STAGE2.json` gives the Eye null histograms. Each tail in `STAGE3.json` is one plus the count at or above its observed coverage, divided by 10,001. Residues are listed by descending frequency, with ties in ascending numeric order. The program preserves zero-based digit and direction indices.
