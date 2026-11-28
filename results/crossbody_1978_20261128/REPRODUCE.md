# Replaying step 1978

The [freeze](FREEZE.json) pins the source, inputs, budgets and scoring rule.
The 1966 practice archive contains the matched controls and both pilot packets
at each crib length. The pilots already have the required shared-prefix tree.
Step 1956's [reproduction instructions](../movefree_1956_20261127/REPRODUCE.md)
describe how to recover the separate synthetic evaluator inputs.

This replay creates one fresh ignored run directory and checks the frozen
24-cell English input before invoking the originally frozen solver. Use the
recorded Apple Clang, Python, SciPy and python-sat versions on macOS.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import subprocess
import sys

from cb1978_run import WORK
from ft1578_runtime import ROOT, environment, pin, write
from jl1966_run import frozen_packet

environment(WORK)
launcher = WORK / "jc1978-v1-replay"
subprocess.run(["clang", "-O2", "scripts/jl1966_limit.c", "-o", launcher], check=True)
folder = WORK / "replay-K24-EN1"
folder.mkdir()
path = frozen_packet(folder, 24, "EN1")
cap = 900
with path.with_name("worker.log").open("xb") as log:
    p = subprocess.run(
        [launcher, str(5 << 30), str(cap), sys.executable, "-B",
         ROOT / "scripts/cb1978_worker.py", "solve", path, "first", "abc", str(cap)],
        stdout=log, stderr=subprocess.STDOUT)
write(path.with_name("exit.json"), {"returncode": p.returncode, "packet": pin(path)})
PY
```

The other solver labels are `legacy` for jc1966-v2, `off` for the v1
compatibility path, and `a`, `b`, `c` for individual families. Use a new
directory for each replay. The controller submits at most two one-thread
workers through the compiled CPU guard. It measures awake time with
`CLOCK_UPTIME_RAW` and each worker's CPU use with `wait4`.

At checkpoints, the stock CaDiCaL solver exposes root-fixed literals and
its retained redundant-clause count through the pinned Python extension.
A reader is bound if a site literal is fixed true or all other choices are
fixed false. The probes read solver counters and add no clauses or assumptions.
Ticks are taken between conflict-limited calls. The near-cap tick is requested
five CPU seconds before the kernel cap so the worker can record it.
