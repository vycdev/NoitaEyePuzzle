# Reproduce step 2043

Use Apple Silicon macOS, Clang and Python 3.12 with NumPy. The eight exact practice sheet paths and hashes are in [Stage 0](STAGE0.json). The sibling lane 3 clone supplies those step 2027 sheets. The lane 2 checkout supplies the step 2033 binary and sealed files, the cached Project Gutenberg editions, and the committed co2012 reader. Use the exact paths and source hashes in the [freeze](FREEZE.json).

A reproduction uses an empty task output directory in a separate checkout with the same input layout. Initialize its clock and run the three commands below. Stages 3 and 4 are conditional inside the controller. Run a new experiment clock for a reproduction. CPU-timed proposal counts can vary even with the frozen seeds.

```sh
mkdir -p results/densebank_2043_20261128/generated/tmp
python -B - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
import time

now = datetime.now(timezone.utc).isoformat()
start = time.clock_gettime(time.CLOCK_UPTIME_RAW)
out = Path("results/densebank_2043_20261128/START.json")
with out.open("x") as f:
    json.dump(dict(start_utc=now, start_awake_s=start, cap_awake_s=12600,
                   deadline_awake_s=start + 12600), f)
    f.write("\n")
PY
python -B scripts/db2043_run.py intake
python -B scripts/db2043_run.py diagnostic
python -B scripts/db2043_search.py run
```

The weighted path recurrence for the bank grade maximizes the number of ordinary reads a candidate can retain. For each separator site with zero anchor loss, it fixes the forced reset origins and excludes the separator, both neighbours and the no-double forbidden site from ordinary reads. The pinned glyphs share a weighted path. Separate unpinned glyphs each maximize their retained reads over available origins and their own independent paths. Every legal full key obeys those restrictions. Relaxing origin uniqueness among unpinned glyphs, their shared bank and its size constraint can only increase coverage. Subtract from the number of ordinary reads and minimize across eligible separator sites. An exact fit failure raises this lower bound to at least one. A structurally empty bank admits the reporting cap of one more than the number of ordinary reads. On the small decks the native grade enumerates legal banks and optimizes reset assignments exactly. The independent oracle enumerates full permutations and banks.

For the density sampler, each prefix-trie decision has one age and one accumulated space count shared by all descendants at that prefix. The first value updates both quantities, after which the child counts multiply. Terminal nodes filter on the associated bodies' bands. Integer weights make this sampler uniform over the entire constrained schedule space. The diagnostic shell bins use the step 2033 legal walk and new frozen draw seeds.

The first Stage 1 attempt reached its receipt writer and hit mixed-type sorted JSON keys. The [correction receipt](STAGE1_RECEIPT_FIX.json) and initial freeze record preserve the original commitment. The correction stringifies bin keys and reruns the same draws.
