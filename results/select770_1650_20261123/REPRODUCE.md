# Reproduce step 1650

Use the original clone path, pinned Mac Python 3.12 venv and Apple Clang.
The two regenerated dynamic libraries preserve the original step 1648
Mach-O install names. Run in a disposable checkout or move these step
1650 receipts and the task's ignored output directory aside first. Leave
the step 1648 and 1619 receipts and the language models in place.

```sh
umask 077
mkdir -p generated/select770_1650/{tmp,cache,sources,packets,keys}
printf '*\n' > generated/select770_1650/.gitignore
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export TMPDIR="$PWD/generated/select770_1650/tmp"
export XDG_CACHE_HOME="$PWD/generated/select770_1650/cache"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
python -B - <<'PY'
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

out = Path("results/select770_1650_20261123/START.json")
now = datetime.now(UTC).isoformat()
disk = shutil.disk_usage(".").free
with out.open("x") as f:
    json.dump(dict(start_utc=now, anchor_utc=now, start_awake=clock_gettime(CLOCK_UPTIME_RAW),
                   cap_seconds=10800, start_disk_available_kib=disk//1024,
                   disk_free_at_anchor_bytes=disk), f, indent=2)
    f.write("\n")
PY
python -B scripts/s770_1650_run.py
python -B scripts/s770_1650_panel.py opened
python -B scripts/s770_1650_panel.py fresh
python -B scripts/s770_1650_close.py
```

Stage 1 downloads the pinned byte version of Gutenberg 2524 and rebuilds
the archived positive and shuffle. It matches the model and source hashes,
two native libraries, both regenerated pool streams, both sets of score
profiles and both frozen decisions. Stage 2 reads only the previously
opened EN0 public packet and released answer in lane 1's named step 1605
tree and the single unchanged-arm prefix receipt in lane 1's step 1619
results. The crop is reconstructed locally and checked byte for byte
against the 1619 hash. The original external files stay read-only. Stage
3 downloads the four works recorded in the fresh freeze, compares them
with the selector's source inventory and applies the recorded seeds.
Fresh search times and conflict counts depend on machine load.

`FRESH_INPUTS.json` lists the retained packets, planted witnesses and
their hashes. `PREFIX_*.json` and any `POOL_*.json` list timed worker
outputs and recovered keys. Use the public packet, cropped crib and
recovered prefix key as pool inputs. The original run's fresh inputs are
opened development material. They can support dispatch and regression
checks for a subsequent sealed trial.
