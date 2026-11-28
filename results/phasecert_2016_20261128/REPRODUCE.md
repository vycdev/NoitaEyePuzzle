# Replay the synthetic packets

The ignored files `generated/correctness.json` and `generated/pilot.json`
contain synthetic sources, keys and glyphs. The original byte sizes and
SHA-256 hashes are in [STAGE1.json](STAGE1.json) and [STAGE2.json](STAGE2.json).
[FREEZE.json](FREEZE.json) pins dependencies, held-out Gutenberg files,
seeds and framing. The inherited loader checks the local book paths first
and then the exact same paths in the primary clone's earlier corpus cache.

Run this from the repository root to reproduce and verify the two packets.
It uses the synthetic draw code and does not open the Eye glyphs.

```sh
pc2016_work="$PWD/results/phasecert_2016_20261128/generated"
mkdir -p "$pc2016_work"
export TMPDIR="$pc2016_work" TMP="$pc2016_work" TEMP="$pc2016_work"
export XDG_CACHE_HOME="$pc2016_work"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PYTHONPATH=scripts "$HOME/eyeloop/venv/bin/python" -B - <<'PY'
from hashlib import sha256
import json
from time import CLOCK_UPTIME_RAW, clock_gettime

import pc2016_run as run

previous = run.start()
run.start = lambda: previous | {"conservative_uptime_origin": anchor}
anchor = clock_gettime(CLOCK_UPTIME_RAW)
run.check_disk()
frozen = run.read(run.OUT / "FREEZE.json")
assert frozen["versions"] == run.versions()
assert all(run.pin(run.ROOT / path) == pin for path, pin in frozen["files"].items())
for stage, mode in ((1, "correctness"), (2, "pilot")):
    packets = dict(run.draw(frozen, mode))
    payload = (json.dumps(packets, indent=2, sort_keys=True) + "\n").encode()
    expected = run.read(run.OUT / f"STAGE{stage}.json")["packets"]
    assert (len(payload), sha256(payload).hexdigest()) == (expected["bytes"], expected["sha256"])
    target = run.ROOT / expected["path"]
    if target.exists():
        assert target.read_bytes() == payload
    else:
        target.write_bytes(payload)
    print(mode, expected["sha256"])
PY
```

The per-arm null histograms in [STAGE2.json](STAGE2.json) retain the
399-draw early and all-clock distributions. Lower ranks count ties.
The before and after opening counts use the unweighted schedule census.
