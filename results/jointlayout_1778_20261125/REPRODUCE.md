# Reproduce JOINTLAYOUT1778

The start receipt pins the repository used for the experiment. Stage 0 verifies the step 1776 source, code and seed records, fetches four public source files by hash, and regenerates six plants and four shuffled inputs. It checks both historical packet bytes and evaluator bytes where applicable. Stage 1 uses only the archived English L1249 and Finnish W4 plant packets. [Start](START.json) · [Stage 0](STAGE0.json) · [Pilot protocol](PILOT_PROTOCOL.json)

In a disposable checkout with Python 3.12, NumPy, SciPy, python-sat and the macOS Clang toolchain, initialize a fresh clock and use an empty `generated/jointlayout_1778` directory. The command writes new timing receipts in this checkout.

```sh
python -B - <<'PY'
import subprocess
import sys

sys.path.insert(0, "scripts")
from ft1578_runtime import awake, free_disk, utc, write
from jl1778_data import OUT, setup

started = awake()
start_utc = utc()
setup()
write(OUT / "START.json", dict(start_awake=started, start_utc=start_utc,
    hard_awake_seconds=12600, free_bytes_at_checkpoint=free_disk(), workers=1,
    origin=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()))
PY
python -B scripts/jl1778_data.py
python -B scripts/jl1778_pilot.py
python -B scripts/jl1778_audit.py
```

The guarded children run in sequence. Each output records charged CPU, awake time, sampled threads and peak RSS. Caps can affect how much of the proposal or repair completes. The per-site scores and perturbations are deterministic. [Site scores](PILOT_RANKS.json) · [Sensitivity cells](PILOT_CELLS.json) · [Pilot decision](STAGE1.json)
