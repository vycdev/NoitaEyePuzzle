# Reproduction and preservation

The receipts are historical; `run.py` embeds the original start and delivery cap. Reproduction after that window requires a separately reviewed clock override and a fresh output directory; do not modify the historical receipts or pretend a replay is the original frozen run. The source clones are read-only. Exact dependency paths and hashes are in `RUNTIME_PINS.json` and producer `DEPENDENCIES.json`; `GENERATED_MANIFEST.json` records ignored synthetic outputs. Python 3.12/SciPy and Node are required. Use one numerical thread and keep temporary files in the task's ignored generated directory. This task's `PRECHECK_PASS` is only a component receipt; see `GATE_AUDIT.json` for the incomplete end-to-end gate and late validator.

With dependencies authenticated, in a separately prepared fresh copy of this task's directory run:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_m24_complete_redteam_20261029/prepare_saved.py
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle PYTHONDONTWRITEBYTECODE=1 UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 results/tc_m24_complete_redteam_20261029/worker.cjs results/tc_m24_complete_redteam_20261029/generated/jobs.json results/tc_m24_complete_redteam_20261029/generated/replay.jsonl 134000000 <future-deadline-unix-seconds>
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_m24_complete_redteam_20261029/run.py precheck
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_m24_complete_redteam_20261029/run.py run
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_m24_complete_redteam_20261029/posthoc_key_audit.py
```

The generator refuses to overwrite packet files. The pilot controls continuation to main; preserve a pilot failure instead of changing seeds or thresholds. A new binding study must rehearse every exact controller, validator, uncertainty and finalizer command on saved-only inputs, then freeze and draw a disjoint new namespace; this replay does not cure this run's omission.
