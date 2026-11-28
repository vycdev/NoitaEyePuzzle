# Replay step 2030

Use a separate checkout with this step's two scripts and an empty
`results/spacetrim_2030_20261128/`. Preserve the original receipts. Use
Python 3.12, the OR-Tools version in [FREEZE.json](FREEZE.json), and Z3 for the
step 2029 core replay. Put the hash-matching step 2029 practice input and
answer files and the four named step 2027 homophonic source packets at the paths
in the freeze and Stage 2. The referenced step 2029 and step 2027 reproduction
notes cover restoration or regeneration of those files. The Eye replay requires
authorization to read the single glyph file identified in [EYE_ACCESS.json](EYE_ACCESS.json).

```sh
mkdir -p results/spacetrim_2030_20261128/generated
python -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime, monotonic
import json

path = Path("results/spacetrim_2030_20261128/START.json")
utc = datetime.now(timezone.utc).isoformat()
with path.open("x") as stream:
    json.dump(dict(utc=utc, resume_sample_utc=utc,
                   resume_sample_uptime=clock_gettime(CLOCK_UPTIME_RAW),
                   original_monotonic=monotonic(), pre_resume_awake_seconds=0,
                   hard_awake_seconds=7200, max_workers=2, clock="CLOCK_UPTIME_RAW"),
              stream, indent=2)
PY
python -B scripts/tr2030_run.py all
python -B scripts/tr2030_connected.py
```

The seed for each synthetic draw is derived from SHA-256 of
`tr2030-v1/<label>`. Each stage is checkpointed, and the `all` command skips
finished stages. Compare objectives, complete class sets, and replayed
witnesses. Different solver versions can change tie-breaking and the sampled
classes of a capped practice enumeration.

All logged body and pair coordinates are zero-based after stripping the
frame. Window IDs are one-based in `TIES.json` order. A pair supported by
multiple windows survives until all its supports are removed. An end offset
counts once per window and corresponds to one cell at each aligned end.
