# Reproduce step 2081

Use macOS, Apple Clang and the Python 3.12 research environment. Run from the repository root in a disposable checkout and preserve the original receipts. Copy the two exact raw public books from the tz2034 freeze and the four files in the step 2076 `generated/build` directory named in `STAGE0.json`. The optional archived tz2034 intake gives the generator comparison. The only Eye-derived input to the program is the coordinate layout from the step 2013 freeze.

Create the step output directory and its ignored `generated` directory, then record a new UTC and `CLOCK_UPTIME_RAW` start. Keep `hard_awake_s` at 12600. Do the following in sequence.

```sh
mkdir -p results/windowseed_2081_20261129/generated
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime
import json
out = Path('results/windowseed_2081_20261129/START.json')
with out.open('x') as dst:
    json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),
                   uptime_s=clock_gettime(CLOCK_UPTIME_RAW), hard_awake_s=12600), dst)
PY
~/eyeloop/venv/bin/python -B scripts/ws2081_run.py stage0
~/eyeloop/venv/bin/python -B scripts/ws2081_run.py stage1
~/eyeloop/venv/bin/python -B scripts/ws2081_closeout.py
```

The generator uses its `step2081-preflight` and `step2081-dev` labels with the pinned intake and pilot book quarters. The Stage 1 seeds derive from `step2081/wsd2081-v1` and the case and arm names. Per-body shuffle permutations fix all labels through the body's longest shared opening and fork cell. They preserve each window leg's equality pattern and zero doubles. The independent-key control runs on each unchanged plant packet using a different generated move and site and compares against that independent reset deck. The 256 uniform comparisons per case use a separate seed.

The filter groups repeated offsets and tests independent triangles and squares across different windows. Its rank weights 2-, 3- and 4-edge evidence by 8, 4 and 1, then halves the weight per 32 clocks at the earliest later endpoint. Consistent components must fit into disjoint slots. Placement uses 16 packing and fill starts, every joint rotation and up to two sweeps of single-component rotations. The lowest exact S chooses the seed. The pinned native repair runs in the true-deck precheck. Gate W stops the seeded repair pilot. Native timing fields can vary across repeats. The compact receipts pin the original outputs.
