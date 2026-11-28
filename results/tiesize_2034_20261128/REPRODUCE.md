# Reproduce step 2034

Use a disposable checkout with these scripts and an empty step 2034 results directory. Keep the original receipts. Use macOS Python 3.12 and the package versions and exact source pins in `FREEZE.json`. Restore the two pinned public book files, the step 2030 Eye body cache, and the step 2029 Separator practice packet. The replay verifies the last two against their original receipts. The synthetic workers only load public books, repaired window coordinates and fork geometry.

```sh
mkdir -p results/tiesize_2034_20261128/generated
python -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime
import json
out = Path('results/tiesize_2034_20261128/START.json')
now = datetime.now(timezone.utc).isoformat()
with out.open('x') as stream:
    json.dump(dict(utc=now, clock_sample_utc=now,
                   uptime_at_start=clock_gettime(CLOCK_UPTIME_RAW),
                   hard_awake_s=10800, workers=2, clock='CLOCK_UPTIME_RAW'), stream, indent=2)
PY
python -B scripts/tz2034_run.py stage0
python -B scripts/tz2034_run.py freeze
python -B scripts/tz2034_run.py begin --phase pilot
python -B scripts/tz2034_run.py worker --phase pilot --shard 0 &
first=$!
python -B scripts/tz2034_run.py worker --phase pilot --shard 1 &
second=$!
first_status=0
second_status=0
wait "$first" || first_status=$?
wait "$second" || second_status=$?
test "$first_status" = 0 && test "$second_status" = 0 && python -B scripts/tz2034_run.py collect --phase pilot
```

If `FRESH_FREEZE.json` was produced, repeat the begin, worker and collect commands with `--phase fresh`. Each worker writes one synthetic sheet with its key and score receipt at a time. Replaying a worker command skips completed cases. Stage 2 uses the gate statistic and direction in `FRESH_FREEZE.json`. Solver search timing may affect which metrics prove optimal before the cap.

To regenerate a specific keyed sheet without scoring, run the following with the phase, arm, language and index from its manifest label. The intake book slice and all pilot and fresh seed derivations are committed in the freeze.

```sh
PYTHONPATH=scripts python -B - intake SEP6 en 1 <<'PY'
import sys
from tz2034_runtime import OUT, WORK, read, write
from tz2034_run import Generator
phase, arm, lang, index = sys.argv[1:]
path = WORK / 'sheets' / phase / f'{phase}-{arm}-{lang}{index}.json'
write(path, Generator(phase, read(OUT / 'FREEZE.json')['books']).sheet(arm, lang, int(index)), compact=True)
PY
```

The Eye reference uses the exact step 2030 numbers. The stage 0 reoptimization repeats three historical objectives for a regression check and produces no new Eye model or puzzle key.
