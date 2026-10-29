# Reproduction

Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python` with NumPy/SciPy; Node
with `--single-threaded --v8-pool-size=1`. Set `PYTHONDONTWRITEBYTECODE=1`,
`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=VECLIB_MAXIMUM_THREADS=1`
and `UV_THREADPOOL_SIZE=1`. The commands' common runtime sets numerical pools,
TMPDIR and XDG_CACHE_HOME to this task's ignored generated directory. No package
installation or network fetch was needed. One active compute worker at a time;
all child workers are synchronously awaited and exit before the next command.

Do not overwrite these receipts. Reproduce in a new checkout with an empty
copy of this task's generated directory; retain all pinned dependency bytes.
The historical saved inputs are explicitly read-only in the lane2 clone:
`/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl`
and `confirm_scores.jsonl`. Their SHA256/size are pinned by PRECHECK and the
protocol and authenticated against the committed original manifest. Runtime
paths are in ACCESS.json. All nine public corpus files are individually pinned;
no other ignored data or Eye input is required. BASE source law is the exact
step121 TB3 constructor; no source adapter or replacement corpus was needed.

From the repository root, using `P=/Users/vycdev/eyeloop/venv/bin/python`:

```
PYTHONDONTWRITEBYTECODE=1 $P results/marathon16_20261029/catalog.py
node --single-threaded --v8-pool-size=1 results/marathon16_20261029/tiny.cjs results/marathon16_20261029/TINY.json
```

The saved hand rehearsal is the short Python command in the task's scientific
history: call `common.node('hand',[{}],'hand',300)`, replay every emitted trace
using `physical.Machine`, and write HAND.json with the three48-tick checks.
The resulting hands contain no natural source/key draw. Then:

```
PYTHONDONTWRITEBYTECODE=1 $P results/marathon16_20261029/prepare.py
PYTHONDONTWRITEBYTECODE=1 $P results/marathon16_20261029/freeze.py
PYTHONDONTWRITEBYTECODE=1 $P results/marathon16_20261029/run.py pilot
PYTHONDONTWRITEBYTECODE=1 $P results/marathon16_20261029/run.py main
PYTHONDONTWRITEBYTECODE=1 $P results/marathon16_20261029/run.py validate
PYTHONDONTWRITEBYTECODE=1 $P results/marathon16_20261029/run.py finalize
```

The scientific bulk replays deterministically from214 namespace, pilot214020000
and main214100000 with the frozen balanced-ID scan. Protocol dates/hashes and
clock receipts naturally describe the original run; compare regenerated packets
and scores, not new wall timestamps. The independent decoder reconstructs the
PRF and all visited context transitions itself. The frozen renderer output is
retained in generated/report_frozen_renderer.md; EDITORIAL_ADDENDUM records the
short outcome lead and cache-placement disclosure in the delivered note.

Ledger folding is a separate, completed destructive-to-pending documentation
operation. `fold.py` with the retained LEDGER_FOLD receipt checks idempotence;
it does not fold new arrivals. A clean historical replay needs the eleven exact
pending blobs from Git plus the pre-fold IDEAS hash. Their full transformed
prose and hashes are in LEDGER_FOLD.json. Never apply this historical fold to
new pending files or overwrite the historical protocol to bypass pin checks.

For exact pilot/main packet and score replay **after the historical clock cap**,
use the post-seal delivery helper, which verifies all original frozen pins and
compares newly generated packets/scores byte for byte. Use unused prefixes:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon16_20261029/reproduce.py pilot replay214pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon16_20261029/reproduce.py main replay214main
```

The exact saved hand-rehearsal command for a fresh reproduction directory is:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import sys
sys.path.insert(0,'results/marathon16_20261029')
from common import *
import physical
node('hand',[{}],'hand',300)
for q in rows(GEN/'hand_packets.jsonl'):
    m=physical.Machine(q['key'])
    pt,states=m.codec(q['output'],trace=True)
    assert pt==q['input'] and states==q['states']
save('HAND.json',dict(status='PASS',independent_PRF_tables_and_all_states=True,models=ARMS,ticks_each=48))
PY
```
