# Reproduce step 2027

Use Python 3.12 with SciPy, NumPy and python-sat, plus Apple Clang. The historical
clock receipts stay in Git. For a full rerun use a separate checkout, with the
named public and practice inputs copied into their original ignored paths.
Archive that checkout's old step 2027 start and freeze receipts before creating
a new clock. Keep temporary outputs under this step's ignored `generated/`
directory and use one controller and one worker at most.

```sh
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
step=results/schedprice_2027_20261128
mkdir -p "$step/generated"
python -B - <<'PY'
import json
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

now = datetime.now(timezone.utc).isoformat()
path = Path("results/schedprice_2027_20261128/START.json")
with path.open("x") as f:
    json.dump(dict(utc=now, clock_sample_utc=now, clock="CLOCK_UPTIME_RAW",
                   uptime_seconds=clock_gettime(CLOCK_UPTIME_RAW),
                   hard_awake_seconds=10800, max_workers=2), f, indent=2)
PY
TMPDIR="$PWD/$step/generated" clang++ -O3 -std=c++20 -Wall -Wextra -Werror \
  scripts/sp2027_rank.cpp -o "$step/generated/sp2027_rank"
python -B scripts/sp2027_run.py 0
python -B scripts/sp2027_run.py 1
python -B scripts/sp2027_run.py 2
python -B scripts/sp2027_run.py 3
python -B scripts/sp2027_short.py
```

The intake reads `EYE_LAYOUT.json` from step 2011, the layout and trims in
step 2013's `FREEZE.json`, steps 2019/2023's four archived practice pairs
`en11`, `en2`, `fi1`, and `fi2` pinned in step 2019's `STAGE2.json`, and
the four public held-out book files pinned in step 2000's `PROTOCOL.json`.
Step 1 reads only the trigram CSV pinned by step 2011's `EYE_ACCESS.json`.
Stage 3 trains on the five public files in step 2000's `training_pins`.
The four books used in stages 0 and 2 are separate from those five. Stage 2
mines the two halves of its books independently with a 300-character buffer.
The first halves supply the empirical rates and the second halves supply the
eight rank sheets. All eight preserve every selected native opening through
its fork. The plant builder installs the 18 original windows in the continuation
and keeps the 246 step-2013 repaired pairs as rank constraints. The ledger and
map were consulted as read-only records.

For a rerun from the retained files, use the frozen score tables, group
offsets, packets, and seeds. A stage 3 rerun can remove its own
`generated/price-*-ranks.json` checkpoints in the reproduction checkout, then
reuse the frozen files and binary. Rebuilding the binary can change its hash
through macOS linker metadata. In that case regenerate the freeze in the
reproduction checkout and compare the tables, inputs and results. Preserve the
original receipts. See the [retention manifest](RETAINED.json) for exact paths
and hashes. No synthetic plaintext is needed in the tracked results.
