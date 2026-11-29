# Reproduce step 2070

Use a fresh step-owned results directory in a lane 3 checkout, Apple Clang 21 and the Python 3.12 environment. The exact historical source, build, and practice-input pins are in `BUILDS.json` and step 2065's receipts. The repair build reads the named lane 2 archive sources and step 2061 receipts at `00432cfdf`. All native programs run on synthetic Separator practice packets. The pupil packet supplies the current deck, space site and glyphs, with zero known letter names.

Write the UTC start and measured-awake limit to `START.json` before launching children. Substitute a fresh output directory in the reproduction checkout when preserving earlier receipts.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
import time

path = Path("results/scoutrepair_2070_20261129/START.json")
path.parent.mkdir(parents=True, exist_ok=True)
with path.open("x") as stream:
    json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),
                   uptime_s=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                   hard_awake_s=12600), stream)
PY
~/eyeloop/venv/bin/python -B scripts/sr2070_run.py prepare
# Run the pilot when Stage 0 passes.
~/eyeloop/venv/bin/python -B scripts/sr2070_run.py stage1
~/eyeloop/venv/bin/python -B scripts/sr2070_run.py en2
```

The unchanged step 2065 scout handles an admitted starting deck. A refusal or a stop before the first post-space cell opens the swap menu. Exact whole-body S under one fixed two-site proxy move ranks the retry decks. This score holds the same proxy move for all decks. The eight best singles and eight best distinct two-swap endpoints get the opening feasibility check. At most three admitted decks get a co2012 search using the shorter ladder. The initial scout keeps up to three distinct legal moves. CPU-based epoch rollovers can change search trajectories across repeats.

The frozen br2061 arm K with its top-24 menu holds each scouted move fixed. The 600 CPU-second repair allowance is shared across the retained seeds. Re-scout runs on the repaired decks in increasing exact S, with first and later caps of 300 and 90 CPU seconds. The optional exact-S joint descent allows at most four accepted deck transpositions from each repaired deck. Four obeys the requested wrong-card count plus four bound without using the unknown planted count. Proposals and final selection use solver-visible data. The evaluator independently certifies full physical and coordinate replay, then compares the sealed text to the answer. EN2 is a separate report-only panel seeded with the three retained moves.

If the pilot meets its gate, run `freeze`, commit and push the code and protocol, then run `stage2`. The gate command verifies the protocol in `origin/main` before generation. Run `stage3` only if P14 passes. Run `closeout` to pin the retained ignored artifacts.
