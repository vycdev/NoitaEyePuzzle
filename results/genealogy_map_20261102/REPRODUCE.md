# Reproduce step 893

Run from repository root. Existing Python 3.12 venv with numpy/scipy and
Apple clang++ is sufficient. No installation, network, Eye file, or historical
bulk row is required. Exact public book input is pinned in INPUTS.json and
read-only at the Books path inherited from 892. The generic framing facts are
read from 871's committed PROTOCOL.json. Generated/ is ignored.

The law, source, tree/text/null roles, index and stage are SHA-256 seed inputs;
all active draws start `893|r1|...`. Selection, pilot, tree census, supplied
control, main and prose namespaces are distinct. Threshold sensitivity keeps
the confirmation namespace to replay trees and text seeds, and writes to a
separate threshold-specific output directory. The generated manifest pins
every bulk row file and the independently compiled counter.

```sh
export TASK893_PY=/Users/vycdev/eyeloop/venv/bin/python
export TASK893_DIR="$PWD/results/genealogy_map_20261102"
export TMPDIR="$TASK893_DIR/generated"
export XDG_CACHE_HOME="$TASK893_DIR/generated"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1
"$TASK893_PY" "$TASK893_DIR/run893.py" census
"$TASK893_PY" "$TASK893_DIR/run893.py" controls
"$TASK893_PY" "$TASK893_DIR/run893.py" pilot
"$TASK893_PY" "$TASK893_DIR/run893.py" selection
"$TASK893_PY" "$TASK893_DIR/run893.py" confirm
"$TASK893_PY" "$TASK893_DIR/run893.py" sensitivity
/usr/bin/clang++ -O2 -std=c++17 -dynamiclib "$TASK893_DIR/recount893.cpp" -o "$TASK893_DIR/generated/recount893.dylib"
"$TASK893_PY" "$TASK893_DIR/recount893.py"
"$TASK893_PY" "$TASK893_DIR/validate893.py"
"$TASK893_PY" "$TASK893_DIR/replay893.py"
"$TASK893_PY" "$TASK893_DIR/finalize893.py"
```

The original run's NumPy-bool receipt fix resumed already completed pilot
tables without changing draws. The delivered run script completes that same
pilot in one invocation. Build repairs and immutable stage-one pins are kept.
Tree-only witnesses are a certified lower bound; the unresolved gap to the
optimistic capacity relaxation is not relabelled as impossible trees. Clock
receipts and elapsed times are naturally run-dependent. The absolute original
start enforces this run's three-hour cap; a later reproduction must explicitly
record its new start and preserve this run's receipts elsewhere first.

No shared map build is performed. Delivery stages only the owned paths and
runs `scripts/check_artifact_budget.py --staged` (or its supported default)
with the same Python, then commits and pushes to origin main.
