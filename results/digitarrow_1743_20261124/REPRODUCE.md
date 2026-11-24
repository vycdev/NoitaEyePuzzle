# Reproduce DIGITARROW1743

Run from the repository root on macOS with Python 3.12 and the NumPy
version in `PROTOCOL.json`. All writes below go to the task's ignored
scratch directory, with a fresh awake clock anchor.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
mkdir -p generated/digitarrow_1743/replay generated/digitarrow_1743/tmp
printf '*\n' > generated/digitarrow_1743/.gitignore
export DA1743_OUT="$PWD/generated/digitarrow_1743/replay"
export TMPDIR="$PWD/generated/digitarrow_1743/tmp"
python -B - <<'PY'
from datetime import datetime, timezone
import json, os
from pathlib import Path
import time

start = dict(utc_start=datetime.now(timezone.utc).isoformat(),
             awake_anchor=time.clock_gettime(time.CLOCK_UPTIME_RAW),
             awake_limit_seconds=9000)
Path(os.environ["DA1743_OUT"], "START.json").write_text(json.dumps(start) + "\n")
PY
for stage in 0 1 2 3; do
    python -B scripts/da1743_run.py "$stage" || exit
done
python -B scripts/da1743_audit.py
```

Stages 0 and 1 reproduce their full receipts. The protocol, pilot and
Eye receipt pins reflect the replay output paths. Numerical data,
templates, seeds, packet digests, permutation digests and the audit
reproduce unchanged. Stage 3 requires the frozen pilot pass before
loading the glyphs for digit scoring. The audit verifies saved
histograms and uses toy strata for its conditional-null check.
No large generated inputs or outputs are needed.
