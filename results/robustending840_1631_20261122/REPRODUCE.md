# Reproduce the step 1631 comparison

Use the pinned Mac Python environment. The exact public source files, score
tables, stock worker sources, seeds and selector constants are in
`RULE_FREEZE.json`. The opened 899 and 840 input pins are listed in
`POSITIVE_899.json` and `ARCHIVE_840_SEAL.json`. Keep the published receipts
in this directory. In a disposable checkout with the ignored inputs copied
to their pinned locations, move the generated step 1631 JSON receipts aside,
leave the plan in place, and start from an empty `generated/rung1631`.

```sh
mkdir -p generated/rung1631/{tmp,cache,logs,outputs,eval}
printf '*\n' > generated/rung1631/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import UTC, datetime
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime

stamp = clock_gettime(CLOCK_UPTIME_RAW)
utc = datetime.now(UTC).isoformat()
path = Path("results/robustending840_1631_20261122/START.json")
with path.open("x") as stream:
    json.dump(dict(utc=utc, sampled_utc=utc, start_awake=stamp,
                   hard_awake_seconds=10800, pools_deadline_awake_seconds=2700,
                   start_disk_free_bytes=disk_usage(".").free), stream, indent=2)
    stream.write("\n")
PY
~/eyeloop/venv/bin/python -B scripts/rung1631_run.py positive
~/eyeloop/venv/bin/python -B scripts/rung1631_run.py practice
~/eyeloop/venv/bin/python -B scripts/rung1631_replay.py
```

The practice action generates both panels before grading and seals each decision
file before the evaluator reads that panel's answers. The retrospective 840
action runs the locked rule and confirms the published grade and the timed
stop. The compact 840 witness stores the reset deck and changed entries for
each move row. Restore the remaining entries to identity and use the supplied
floor readers to decrypt. On replay, reset the deck at each message, emit at
the current letter's reader, and pull from `(old + 1) mod 29` after emission.
