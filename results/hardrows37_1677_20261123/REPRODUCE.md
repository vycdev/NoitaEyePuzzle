# Reproduce step 1677

Use Python 3.12, PySAT with the native CaDiCaL 3.0.0 pin, and the frozen 1665 formula and scheduling sources. The native activity bridge implements the two public callbacks documented in the CaDiCaL 3.0.0 header. [Formula and dependencies](../split43_1665_20261123/FREEZE.json) · [CaDiCaL header](https://raw.githubusercontent.com/arminbiere/cadical/rel-3.0.0/src/cadical.hpp)

Keep the original receipts. In a separate replay checkout, clear only copied step 1677 outputs, keep the four task directories in the same layout, and initialize a new awake clock. The harness expects the opened `pilot-en` and `fi0` inputs at the pinned step 1668 paths in lane 1, plus the local step 1675 pilot packet and root. Restore only those opened artifacts from the local archive if necessary. No sealed packet, answer or shuffle is needed.

```sh
PYTHON="$HOME/eyeloop/venv/bin/python"
mkdir -p generated/hardrows37_1677/{inputs,evaluator,solver,tmp} results/hardrows37_1677_20261123
printf '*\n' > generated/hardrows37_1677/.gitignore
"$PYTHON" -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, utc, write
from hr1677_common import OUT
start = awake()
write(OUT / "START.json", dict(utc=utc(), start_awake=start, hard_awake_seconds=14400))
write(OUT / "STAGE0_START.json", dict(utc=utc(), awake_seconds=0, deadline_awake=start+1200))
PY
TMPDIR="$PWD/generated/hardrows37_1677/tmp" \
  CLANG_MODULE_CACHE_PATH="$PWD/generated/hardrows37_1677/tmp" \
  clang++ -std=c++17 -O3 -dynamiclib scripts/hr1677_learner.cpp \
  -o generated/hardrows37_1677/solver/learner.dylib
"$PYTHON" -B scripts/hr1677_locate.py
"$PYTHON" -B scripts/hr1677_stage1.py
"$PYTHON" -B scripts/hr1677_run.py 2
"$PYTHON" -B scripts/hr1677_run.py 3
```

Run `"$PYTHON" -B scripts/hr1677_run.py 4` only after a passing stage 3 practice decision. That command builds and round-trips the deterministic English plant and runs its frozen search. The optional shuffle receives up to 1,800 seconds if that much time remains. The exactness fixtures use seed 1675007 and the new English recipe uses seeds 1677000000–1677000003. Learned-clause counts and distributions measured in capped windows depend on how many conflicts the machine processes in those windows. The formula hash uses ordered little-endian signed 32-bit clause literals with a zero after each clause.

The original pilot solver sealed its output before the summary reader hit a missing field in the legacy 1674 snapshot. If the summary reader encounters that schema, run `"$PYTHON" -B scripts/hr1677_close.py` after the child exits. It verifies the sealed decision and builds the comparison without launching a solver.
