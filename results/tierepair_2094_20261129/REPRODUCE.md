# Reproduce step 2094

Run from a macOS workspace with Apple Clang 21.0.0 and the Python 3.12 research venv. Preserve the original receipts by using a fresh step-owned output folder in a reproduction checkout or by copying the receipts aside first. The rebuilt em2064-v1 retains the pinned original Mach-O install name from step 2064. The exact cross-lane baseline, original copied C++ sources and language tables are pinned in [Stage 0](STAGE0.json). Only the ten synthetic sheets in [the sheet manifest](RETAINED.json) are read. To regenerate them if absent, use the commands and pins in the [step 2081 recipe](../windowseed_2081_20261129/REPRODUCE.md).

Create a new measured-awake start file. The original run checked the long-job runner once at launch, with its observed report in the original start receipt. The reproduction needs only the clock values.

```sh
mkdir -p results/tierepair_2094_20261129/generated
~/eyeloop/venv/bin/python -B - <<'PY'
import json
from datetime import datetime, timezone
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

path = Path("results/tierepair_2094_20261129/START.json")
path.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),
                                uptime_s=clock_gettime(CLOCK_UPTIME_RAW),
                                hard_awake_s=12600, workers=1)) + "\n")
PY
~/eyeloop/venv/bin/python -B scripts/tq2094_run.py stage0
~/eyeloop/venv/bin/python -B scripts/tq2094_run.py stage1
~/eyeloop/venv/bin/python -B scripts/tq2094_closeout.py
```

Stage 0 checks the binary hashes and replays a known-key sheet. Stage 1 draws from the `step2094/tq2094-v1` namespace and uses independent label-derived streams for decks and each set of shuffled cells. Closeout recomputes every retained score with a physical list-of-cards replay and exact reader-bank optimization, then independently reranks the primary and extended panels. Timing fields and absolute paths can vary across workspaces. Stage 1's power stop keeps all further search and gate draws closed.

The [freeze](FREEZE.json) pins the retained native instruments, scripts and weight. The [retention manifest](RETAINED.json) locates the two language tables, task-local build copies, pair lists, score draws and known-deck receipts in ignored storage. The step keeps these small files so the experiment can be replayed without regenerating other stages.
