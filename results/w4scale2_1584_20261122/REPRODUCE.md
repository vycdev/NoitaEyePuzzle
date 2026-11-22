# Reproduce step 1584

Use the Mac Python at `~/eyeloop/venv/bin/python` with the step 1577 pinned
`python-sat` and NumPy versions. Run in the step 1584 clone. The tracked
STAGE0 and STAGE1 receipts identify the prior open English development files,
reusable solver, geometry inputs, the two open public source bodies, and detector
build by digest. The existing detector may be rebuilt from
`scripts/tk1310_detect.cpp` using the flags in the step 1581 public generator
manifest. This task used the matching local build. The 29-card count and load
fixtures are the two open development cases from step 1581.

The fresh open seed is `OPEN_MASTER.hex`. The following command regenerates
the open plants and matched shuffles inside ignored `generated/ws1584`.
It records and checks a second independent serialization of every result.
The existing tracked step 1584 receipts are left separate from the rebuild.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from ws1584_runtime import ROOT, WORK, awake, run_child, setup
setup()
output = WORK / "rebuilt-stage1.json"
result = run_child([ROOT / "scripts/ws1584_plants.py", output, "{start}", "{cap}"],
                   output, 1200, awake() + 1205)
assert result["status"] == "PASS", result
PY
```

`scripts/ws1584_scale.py size` and `scripts/ws1584_scale.py search` are the
Stage 2 and 3 controllers. They use the awake clock in the trial's START record,
the budget in PLAN.md and their own launch receipts. For a new replay, use
a separate local checkout and a new stopwatch receipt. The 83-card counts use
the step 1568 packed-mask helper. The 29-card paired count verifies its clause,
literal, variable, family and topology totals against the original path.

`scripts/ws1584_job.py verify` checks the stage 4 inputs and worker pins.
The separate `run` command is reserved for a later owner-directed execution.
