# Reproduce the synthetic pilot

Use a separate clean checkout at the `freeze_revision` in [PILOT.json](PILOT.json), with `origin/main` fetched. The local receipts and code are checked against this Git revision before the pilot. Use the recorded Python and Clang versions in [PROTOCOL_V2.json](PROTOCOL_V2.json), with NumPy 2.5.4.

Restore the four selected public Gutenberg texts to their `raw.path` values using the exact URLs and SHA-256 values in [SOURCES.json](SOURCES.json). That file also inventories the other downloaded candidate editions and the source audit path list. The list can be rebuilt by calling `ac1854_sources.allowlist` in a clean index at the recorded pre-task revision.

Start a fresh awake clock in the replay process. From the checkout root run:

```sh
mkdir -p results/advcycle_1854_20261126/generated
export TMPDIR="$PWD/results/advcycle_1854_20261126/generated"
export XDG_CACHE_HOME="$TMPDIR"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PYTHONPATH=scripts "$HOME/eyeloop/venv/bin/python" -B - <<'PY'
from time import CLOCK_UPTIME_RAW, clock_gettime
from unittest.mock import patch

from ac1854_run import git, pilot

revision = git("rev-parse", "HEAD").decode().strip()
with patch("ac1854_setup.start_anchor", return_value=clock_gettime(CLOCK_UPTIME_RAW)):
    pilot(revision)
PY
```

The replay writes its own pilot receipt and appends to its local clock. Compare its pilot receipt with the archived one.
