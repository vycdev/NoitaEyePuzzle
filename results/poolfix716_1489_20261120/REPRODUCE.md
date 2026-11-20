# POOLFIX716 reproduction

Use macOS, the pinned repository inputs, and `/Users/vycdev/eyeloop/venv/bin/python`. Run from the repository root with bytecode disabled. The watchdog uses `CLOCK_UPTIME_RAW`, a 10,800-second run limit, a 4 GiB child watchdog, and a 6 GiB disk floor. The two correctness children run serially. The toy seed is 14890007 and the pinned CaDiCaL seed is 1409.

The input allowlist is the packet, root, archive, and score paths in [Stage 0](STAGE0.json) and [the Stage 1 freeze](STAGE1_FREEZE.json), plus the opened synthetic evaluator files explicitly pinned by [Stage 1](STAGE1.json). The 1486 stream addendum records the two JSONL sidecars. Relative paths beginning with `../NoitaEyePuzzle/` are read-only archived synthetic inputs from lane 1. The two archived shuffle streams use the same shuffled-text ciphertext and the historical 50% crib. The Stage 1 7/16 view changes only which positions are scored and counted as hidden. No actual Eye input is needed.

To regenerate the controls and analysis in a clean reproduction checkout, start with absent task receipts and an absent task bulk directory. Keep the tracked receipts from the original run for comparison. The original grader is reconstructed by reversing the adapter patch, then the updated grader reads the two phase streams. Time fields and launch receipts vary by machine.

```sh
PY=/Users/vycdev/eyeloop/venv/bin/python
mkdir -p generated/pf1489
patch -R -o generated/pf1489/pools_before_adapter.py scripts/pf1489_pools.py results/poolfix716_1489_20261120/ARCHIVE_ADAPTER.patch
"$PY" -B scripts/pf1489_stage0.py
PYTHONPATH=scripts "$PY" -B - <<'PY'
from pathlib import Path
import runpy
from pf1489_watch import OUT, setup
from sc1409_replay_io import read, write

setup()
namespace = runpy.run_path(str(Path.cwd() / "generated/pf1489/pools_before_adapter.py"))
namespace["freeze"]()
freeze_path = OUT / "STAGE1_FREEZE.json"
freeze = read(freeze_path)
freeze["implementation"]["path"] = "scripts/pf1489_pools.py"
write(freeze_path, freeze)
PY
"$PY" -B scripts/pf1489_pools.py fix-archive-adapter
"$PY" -B scripts/pf1489_pools.py grade
```

The freeze uses the original source hash and exact archive membership. The addendum changes the archive loader for the two 1486 pools. Both implementations use the frozen scores, thresholds, candidate sets, and pass rule. Grading replays archived keys. For a receipt-level audit, compare the per-case grade objects and qualifying names with the original [Stage 1](STAGE1.json).
