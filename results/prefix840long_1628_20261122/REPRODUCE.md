# Reproduce the opened 840-letter run

Use the pinned Mac environment and the exact local files listed in
`FREEZE.json` and the step 1624 freeze. The four answer pins name synthetic
roots already released by step 1605. The stock evaluator reads those
answers for the crop check and after the 899-letter and 840-letter
outputs have been produced. The prefix worker receives only cropped
inputs. The ending worker and its selector receive a masked packet,
language tables and, when available, the solver's prefix key.

In a disposable checkout, move this run's JSON receipts aside and leave
its plan in place. Create a new run directory and record a fresh start
before invoking the runner.

```sh
mkdir -p generated/rung1628/{tmp,cache,logs,outputs,eval}
printf '*\n' > generated/rung1628/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import UTC, datetime
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime

stamp = clock_gettime(CLOCK_UPTIME_RAW)
utc = datetime.now(UTC).isoformat()
free = disk_usage(".").free
assert free >= 6 * (1 << 30)
path = Path("results/prefix840long_1628_20261122/START.json")
with path.open("x") as stream:
    json.dump(dict(utc=utc, sampled_utc=utc, start_awake=stamp,
                   hard_awake_seconds=10800, start_disk_free_bytes=free,
                   anchor_disk_free_bytes=free), stream, indent=2)
PY
~/eyeloop/venv/bin/python -B scripts/rung1628_run.py
```

The runner regenerates the control prefix exports in its own ignored
directory from the pinned shuffle packets and verifies their bytes
against the step 1624 exports. Timed solver results can vary with
machine load. The compact key receipts record every displaced entry in
each move row and the reset deck. To replay a certificate, fill omitted
row entries with the identity, reset the deck for each body, emit at the
floor reader, and pull from `(old + 1) mod 29` for the update. The saved
899-letter input and certificates retain their archived paths.
