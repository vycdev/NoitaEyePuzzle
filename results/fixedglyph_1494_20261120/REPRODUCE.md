# FIXEDGLYPH regeneration

The frozen code and four public prose bodies are pinned in [PROTOCOL.json](PROTOCOL.json). The 10,199,880-byte synthetic packet file is ignored, with its SHA-256 in the `generated` field of [STAGE1.json](STAGE1.json). The command below creates an isolated replay under this task's ignored directory, runs one numerical worker, and compares the packet size and digest and the full pilot receipt. It runs Stage 2 only through the published power guard.

Run from the repository root.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts ~/eyeloop/venv/bin/python - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import time

import fx1494_fixedglyph as task

original = task.RESULTS
task.GENERATED.mkdir(exist_ok=True)
task.RESULTS = Path(tempfile.mkdtemp(prefix="replay-", dir=task.GENERATED))
task.GENERATED = task.RESULTS / "generated"
for relative in ("tmp", "cache"):
    (task.GENERATED / relative).mkdir(parents=True)
start = dict(stage="start", utc=datetime.now(timezone.utc).isoformat(),
             monotonic_start=time.monotonic(), awake_limit_seconds=9000, workers=1)
(task.RESULTS / "CLOCK.jsonl").write_text(json.dumps(start) + "\n")
task.freeze()
task.stage0()
task.stage1()
task.stage2()

from fx1494_audit import audit

audit()
expected = task.read(original / "STAGE1.json")
actual = task.read(task.RESULTS / "STAGE1.json")
for receipt in (expected, actual):
    for item in receipt["generated"]:
        item.pop("path")
assert expected == actual
for name in ("STAGE0.json", "TARGET_EXPOSURE.json", "STAGE2_SKIP.json", "AUDIT.json"):
    assert task.read(original / name) == task.read(task.RESULTS / name), name
print("Replay agrees:", task.RESULTS)
PY
```
