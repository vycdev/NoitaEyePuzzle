# Reproduce step 2029

Use Python 3.12 with the OR-Tools and Z3 versions recorded in [the freeze](FREEZE.json). Use a separate checkout that preserves the original receipts. The commands below assume macOS and one worker. The last command repeats the structural Eye check and requires scope for that read.

```sh
step=results/spaceclass_2029_20261128
mkdir -p "$step/generated/original"
for receipt in START STAGE0_START STAGE0 STAGE1_START FREEZE STAGE1 STAGE2_START EYE_ACCESS STAGE2 STAGE3; do
  if [ -f "$step/$receipt.json" ]; then
    mv "$step/$receipt.json" "$step/generated/original/"
  fi
done
python -B - <<'PY'
import json
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

now = datetime.now(timezone.utc).isoformat()
path = Path("results/spaceclass_2029_20261128/START.json")
with path.open("x") as handle:
    json.dump(dict(utc=now, clock_sample_utc=now, clock="CLOCK_UPTIME_RAW",
                   uptime_seconds=clock_gettime(CLOCK_UPTIME_RAW),
                   hard_awake_seconds=9000, max_workers=2), handle, indent=2)
PY
python -B scripts/sc2029_run.py 0
python -B scripts/sc2029_run.py 1
python -B scripts/sc2029_run.py 2
```

Copy the eight named step 2027 practice packets from the step 2027 checkout into their original ignored paths, or use a hash-matching copy from the step 2028 intake. Use the [step 2027 reproduction instructions](../schedprice_2027_20261128/REPRODUCE.md) and recorded held-out groups if the packets need to be regenerated. Run with a fresh generated directory so the reproduction can save its own practice outputs. The synthetic seed namespace hashes the labels in the runner. Compare feasibility, solution counts, the planted membership checks, and the independently verified core. Solver version changes may affect core choice and enumeration order.

The Eye receipt uses zero-based body and cell indices after frame removal. C1 coordinates name the left cell of the adjacency. C2 coordinates name the start of a block of 21 cells in the primary arm or 31 in the robustness arm. The run restriction applies when both sides of that block contain a space. C3 coordinates give both cells of an aligned pair. The C4 coordinates give the applicable integer cell-count bound. Each core deletion witness lists the selected space glyphs for that deletion.
