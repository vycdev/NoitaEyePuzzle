# Reproduce step 1640

Use macOS with Python 3.12, NumPy and the existing python-sat CaDiCaL 3.0 binding. The generated directory is local ignored storage. The source references and the four score table fingerprints are in [FREEZE.json](FREEZE.json). Score tables can be copied from the exact archived lane-1 `generated/sf1593/assets/` files, as the packer does. The worker accepts the masked packet, copy geometry and score tables. Keep the separate `checker/` directory outside its read allowlist.

Start in a separate checkout with no step 1640 generated files or prior run receipts. Keep the tracked protocol in the results directory. This example uses the step's exact paths. The `panel` command obeys the pilot stop rule.

```sh
py="$HOME/eyeloop/venv/bin/python"
work="$PWD/generated/earlycopyletters1640"
mkdir -p "$work"/{assets,checker,inputs,outputs,tmp,cache} results/earlycopyletters_1640_20261122
export TMPDIR="$work/tmp" TMP="$work/tmp" TEMP="$work/tmp" XDG_CACHE_HOME="$work/cache"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
"$py" -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime
import json

out = Path("results/earlycopyletters_1640_20261122")
row = dict(utc=datetime.now(timezone.utc).isoformat(), monotonic=clock_gettime(CLOCK_UPTIME_RAW),
           clock="CLOCK_UPTIME_RAW", hard_awake_seconds=7200)
(out / "START.json").write_text(json.dumps(row, indent=2) + "\n")
PY
"$py" -B scripts/earlycopyletters1640_panel.py exact
"$py" -B scripts/earlycopyletters1640_panel.py pack
"$py" -B scripts/earlycopyletters1640_panel.py panel
```

The packet and key bytes are deterministic. CPU contention can change where a 120-awake-second run stops. The tiny-deck enumerations have fixed key and text sets. Move the existing step receipts aside in the reproduction checkout before running this sequence, apart from the protocol and this guide. Preserve the archived receipts in the research checkout.
