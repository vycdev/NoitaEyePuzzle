# Reproduction

Run from the lane-8 repository root on the owner-described Mac with the two completed lane-1 bulk streams and pinned source books available. The commands use one worker; do not run the full pass unless the task's doubled-runtime release rule passes against the original awake-time cap. `generated/regeneration` must be empty or absent before the regeneration command. The selection and census are exposed validation, not fresh draws.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/corner_map_e_independent_rebuild_20261030/generated"
export TASK711="$PWD/results/corner_map_e_independent_rebuild_20261030"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/select711.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/extract711.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/auth711.py"
node "$TASK711/discover711.cjs" controls
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/controls711.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/prepare_pilot711.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/discovery_run711.py" pilot
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/discovery_run711.py" slow
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/rebuild711.py" pilot
```

If the release rule passes, the full comparison and its independently rebuilt reports are:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/discovery_run711.py" full
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/rebuild711.py" full
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/serialize711.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/report_rebuild711.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/boundary_report711.py"
```

With an absent `generated/regeneration` directory and a completed full rows file, regenerate eight blocks and verify every saved field and own metric:

```sh
node "$TASK711/regenerate711.cjs"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK711/verify_regen711.py"
```

The first full run in this receipt predates the final fault-harness fix and remains provisional. The hard-cap release test for a corrected rerun failed; do not label those provisional rows a post-correction census.
