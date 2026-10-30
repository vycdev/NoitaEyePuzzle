# Reproduce the exposed step-648 census

Run from lane 13 with the exact authenticated lane-1 step-632 closure and the three confirmation files at the paths in AUTHENTICATION.json. This is an exposed-data recount, not a new blinded experiment. Use a fresh, empty task-owned `generated/` directory; the generator deliberately refuses to overwrite its output. Keep the existing directory if preserving the original receipt, or move it within this task's ignored generated storage. Set the frozen deadline and the deadline argument in the task-local generator calls to the new three-hour UTC deadline if reproducing at a later date; the historical 2026-10-30 deadline is hard-coded for this run. The task-local generator is the authenticated 632 generator with only its absolute code paths and input guard adjusted to allow task-owned output; no generator or scientific counter was imported from step 634.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
P=/Users/vycdev/eyeloop/venv/bin/python
$P results/r63_gate_anatomy_census_20261030/auth648.py
$P results/r63_gate_anatomy_census_20261030/gates648.py
$P results/r63_gate_anatomy_census_20261030/controls648.py
$P results/r63_gate_anatomy_census_20261030/consumer_mutants648.py
$P results/r63_gate_anatomy_census_20261030/preflight648.py
$P results/r63_gate_anatomy_census_20261030/pilot_prepare648.py
$P results/r63_gate_anatomy_census_20261030/pilot648.py
$P results/r63_gate_anatomy_census_20261030/pilot_slow648.py
$P results/r63_gate_anatomy_census_20261030/forecast648.py
$P results/r63_gate_anatomy_census_20261030/full648.py
$P results/r63_gate_anatomy_census_20261030/validate648.py
$P results/r63_gate_anatomy_census_20261030/consumer_check648.py
```

Run sequentially, one worker and numerical thread. Stop if any command fails, or if the measured forecast fails. The full pass writes its own numeric summary before comparing the saved scores. `consumer_check648.py` independently rebuilds the complete numerical JSON and Markdown from retained rows, including the fixed-seed stratified bootstrap, and requires byte equality. Some receipts contain measured runtime and UTC fields and will vary. The archived initial forecast, discovery failure and reporting fix describe the actual historical run and are not created by a clean successful reproduction.
