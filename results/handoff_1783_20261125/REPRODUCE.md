# Reproducing the synthetic hand-off

Use a disposable checkout of the final result with Python 3.12, NumPy, SciPy, python-sat, OR-Tools and the Apple Silicon macOS Clang toolchain. The commands overwrite task receipts in that checkout. The original source hashes and both upstream commits are in [BUILDS](BUILDS.json). All solver files go under `generated/handoff_1783/`.

Initialize the local awake clock and remove copied stage clocks and reusable arm results before a new run.

```sh
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, free_disk, read, utc, write
from ho1783_run import OUT

start = read(OUT / "START.json")
start.update(start_awake=awake(), start_utc=utc(), free_bytes=free_disk())
write(OUT / "START.json", start)
for name in ("STAGE0_START", "STAGE1_START", "STAGE2_START", "STAGE1_FI",
             "STAGE1_CONTROLS", "ARCHIVE_HINT_RETRY"):
    (OUT / f"{name}.json").unlink(missing_ok=True)
PY
python -B scripts/ho1783_run.py
python -B scripts/ho1783_stage1.py
```

The archived 1778 packets regenerate from their original public sources and draw seeds. The first English bank gets its full 30 CPU-second reader allowance on a clean run. The recorded run used part of that allowance on two adapter attempts. CPU and awake caps can affect which searches finish.

Regenerate the opened pilot from the published freeze without a second publication. Use the committed `FREEZE.json` and `FREEZE_PUSH.json`.

```sh
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import read
import ho1783_run as h
import ho1783_stage2 as pilot

h.setup()
h.stage(2)
rule = read(pilot.FREEZE)
h.practice(rule["books"])
for tag in rule["cases"]:
    (h.OUT / f"PILOT_{tag}.json").unlink(missing_ok=True)
pilot.draw(rule)
PY
python -B scripts/ho1783_finish_pilot.py
```

The source, input, key and solver output hashes appear in the compact receipts. The recovery driver checks the published freeze and uses its same case solver with per-case checkpoint formatting corrected.
