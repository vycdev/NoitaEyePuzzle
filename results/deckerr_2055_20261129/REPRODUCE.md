# Reproduce Step 2055

Run from a separate checkout of the Step 2055 freeze on macOS arm64. Use the
same Apple clang and Python 3.12 with NumPy and SciPy. The runtime sets
background priority and one thread per numerical library. The supervisor
launches at most two native workers.

Stage 0 needs the exact Step 2050 eight-blank English practice packet,
archived output and evaluator answer, binaries and two language tables. The
controller reads those pinned files from the sibling `NoitaEyePuzzle` checkout.
For a timed rerun, set aside the Step 2055 result directory in the reproduction
checkout. Preserve the original protocol and receipts for comparison.

```sh
"$HOME/eyeloop/venv/bin/python" -B - <<'PY'
from pathlib import Path
import sys

sys.path.insert(0, "scripts")
from ft1578_runtime import awake, utc, write

out = Path("results/deckerr_2055_20261129")
out.mkdir(parents=True, exist_ok=True)
start = out / "START.json"
assert not start.exists()
write(start, dict(start_utc=utc(), start_awake=awake(), hard_awake_seconds=12600))
PY
"$HOME/eyeloop/venv/bin/python" -B scripts/ec2055_run.py stage0
"$HOME/eyeloop/venv/bin/python" -B scripts/ec2055_run.py freeze1
"$HOME/eyeloop/venv/bin/python" -B scripts/ec2055_run.py stage1
```

Compare source, book, executable and setup pins against the original protocol
before running Stage 1. The seed root fixes the book draws, move sizes, deck
swaps and baseline rankings. For an individual packet, replace its fifth
header field with a future `CLOCK_UPTIME_RAW` timestamp. Send the packet to
`generated/build/ec2055-probe` on standard input. Pass `generated/en.lm` and
`generated/fi.lm` in that order. The reader writes witnesses to standard output.
The observer writes branch, swap and ranking records to standard error.
CPU-timed searches can visit different branches on a rerun. Verify the
recorded ranks against the original sealed logs.
