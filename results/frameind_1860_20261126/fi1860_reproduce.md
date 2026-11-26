# Reproduce the synthetic pilot

Use a separate checkout of the published freeze in [the publication receipt](fi1860_publication.json). Use the Python and NumPy versions in [the protocol](fi1860_protocol.json). Restore the four public Gutenberg editions and the three step 1859 public-source draw receipts named in [the source inventory](fi1860_sources.json). The inventory gives the download URLs and exact hashes. The step 1859 draw receipts come from replaying the [counting-field reference and pilot](../../notes/COUNTFIELD2_20261126.md).

Run from the root of the freeze checkout with `origin/main` fetched. The replacement clock starts a new budget for the synthetic replay.

```sh
mkdir -p results/frameind_1860_20261126/generated
export TMPDIR="$PWD/results/frameind_1860_20261126/generated"
export XDG_CACHE_HOME="$TMPDIR"
export PYTHONPATH=scripts PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -B - <<'PY'
from time import CLOCK_UPTIME_RAW, clock_gettime
from unittest.mock import patch

from fi1860_run import pilot, publication
from fi1860_setup import git

revision = git("rev-parse", "HEAD").decode().strip()
with patch("fi1860_setup.start", return_value=clock_gettime(CLOCK_UPTIME_RAW)):
    publication(revision)
    pilot(revision)
PY
```

Compare the packet SHA-256 and exact tails to [the packet seal](fi1860_packets.json) and [the pilot receipt](fi1860_pilot.json). This procedure runs only synthetic inputs.
