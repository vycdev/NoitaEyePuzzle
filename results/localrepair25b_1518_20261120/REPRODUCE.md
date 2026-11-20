# LOCALREPAIR25B reproduction

Use Python 3.12 from the loop virtual environment with NumPy and Python-SAT CaDiCaL 300. The run uses synthetic packets only. The inputs are the step 1517 EN1 request and its certified 213-text pool, the step 1512 packet and retained stride-15 root, and frozen C1 tables. The request and plan record exact file pins. When the 1517 request is absent, the runner reconstructs its pool from the step 1512 seals.

Start with a fresh task output directory and a new awake clock in a disposable working copy with those pinned inputs available.

```sh
mkdir -p generated/lr1518 results/localrepair25b_1518_20261120
printf '*\n' > generated/lr1518/.gitignore
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
~/eyeloop/venv/bin/python -B - <<'PY'
import datetime, json, pathlib, shutil, time
now = time.clock_gettime(time.CLOCK_UPTIME_RAW)
path = pathlib.Path("results/localrepair25b_1518_20261120/START.json")
with path.open("x") as stream:
    json.dump(dict(utc=datetime.datetime.now(datetime.UTC).isoformat(),
                   awake_start=now, deadline_awake=now + 12600,
                   hard_seconds=12600, start_disk_free_bytes=shutil.disk_usage(".").free), stream)
PY
~/eyeloop/venv/bin/python -B scripts/lr1518_checks.py stage0
~/eyeloop/venv/bin/python -B scripts/lr1518_control.py stage1
~/eyeloop/venv/bin/python -B scripts/lr1518_audit.py
```

The finite and known-key checks use seed 1518007. Both control arms use the frozen CaDiCaL seed. The control planner draws the same pairs from frozen scores and pool disagreement. Every corrected benchmark child includes its cold formula build in the 120-second budget. The build and search snapshots describe the timed runs on this Mac. Cutoffs can yield different counts on another run. The provisional shared-build attempt is retained in bulk with a separate retry receipt.
