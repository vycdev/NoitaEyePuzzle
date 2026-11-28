# Replay the stopped toy check

The checked work stops at Step 1974's toy gate. The source preserves the implementation that generated the discrepancy. The short synthetic witness, priors and exact counts are in [STAGE1.json](STAGE1.json). There is no released Eye handoff.

From the repository root on the macOS executor, the following command reproduces the first assertion failure at sheet index 7. It creates temporary files under the step's ignored generated directory. It uses no Eye glyph input.

```sh
mkdir -p results/openpattern_1974_20261128/generated
export TMPDIR="$PWD/results/openpattern_1974_20261128/generated"
export XDG_CACHE_HOME="$TMPDIR"
export PYTHONPATH=scripts OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B - <<'PY'
from op1974_model import awake, build
from op1974_toys import toy_checks

build()
toy_checks(197401, lambda: None, awake() + 300)
PY
```

For the intake, use `Census` and `statistics` in `scripts/os1967_filter.py` on the first 12 cells of the canonical openings in the committed step 1967 `HANDOFF.json`. The two cost tables are `EN12` and `FI12` in the same file. The unfiltered reference is the second census with `filtered=False`. This reconstructs both rows in [STAGE0.json](STAGE0.json).
