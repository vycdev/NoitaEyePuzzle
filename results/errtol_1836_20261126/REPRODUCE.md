# Replaying step 1836

Use Apple Silicon, Python 3.12, NumPy, SciPy and PySAT. The four previously
opened synthetic inputs and evaluator digests are in the step 1822
`FRESH_INPUTS.json` receipt. Its retained evaluator files and the frozen
native assets from step 1817 must be present at the allowlisted paths.
The precheck restores the original mode of each opened synthetic evaluator
file after checking its digest and both directions of replay.

To repeat the clean ladder in a separate ignored directory, use one worker.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export ET1836_REPLAY=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
python -B scripts/et1836_run.py init
python -B scripts/et1836_run.py 0
python -B scripts/et1836_run.py 1
```

The replay copies its native assets and writes its receipts under
`generated/errtol_1836_replay/`. Preparation draws and corruption positions
are deterministic. CPU and measured awake timings vary with machine load.

The published protocol and seed file give the stage 2–4 order, budgets and
case seeds. To reproduce an individual retained reader decision after the
replay precheck, use its `input` and measured `cap_cpu_seconds` from the
stage receipt. The command below writes a fresh receipt and runs only that
reader. Replace the path, mode and budget with those from the desired arm.

```sh
et1836_input="generated/errtol_1836/inputs/et1836-pilot-fresh-en0-1-0-plant-tolerant.json"
et1836_cap="$(jq -r '.cases["pilot-fresh-en0-1-0"].arms.plant_tolerant.timing.cap_cpu_seconds' \
  results/errtol_1836_20261126/STAGE2.json)"
PYTHONPATH=scripts python -B - "$et1836_input" tolerant "$et1836_cap" <<'PY'
import sys
from et1836_experiment import run_reader
from et1836_run import WORK, prepare_workspace
from ft1578_runtime import ROOT, awake, read, write

source, mode, cpu = sys.argv[1], sys.argv[2], float(sys.argv[3])
end = awake() + 2 * cpu + 120
h, _, _ = prepare_workspace(end)
decision = run_reader(h, "et1836-individual-replay", read(ROOT / source), mode, end, cpu)
write(WORK / "individual-replay.json", decision)
PY
```

For an appended terminal, the exact control records a framing refusal before
launch. The other arms carry the launched-worker timing in their receipts.
The retention manifest records byte sizes and hashes for the original
ignored replay inputs, outputs and necessary assets.
