# LOCALREPAIR25 reproduction

Use the archived step 1512 synthetic packets, root domains, and raw union outputs identified by its `FRESH_ROOTS.json` and per-case seals. Use the frozen C1 tables under `generated/ro25_1504/assets` and the checked-in C1 guard receipt. The grader regenerates only the requested synthetic answer using the original input seal, evaluator seed, and the pinned public source body. The solver reads the packet, layout, domains and certified candidate pool from its request file. It never calls the grader or opens an answer.

Run in a disposable copy with the archived paths available and an empty task output area. The input seals use absolute paths on the owner's Mac. Use the local Python 3.12 environment with NumPy and Python-SAT (CaDiCaL 300), and create a new awake clock in the disposable copy.

```sh
mkdir -p generated/lr1517 results/localrepair25_1517_20261120
printf '*\n' > generated/lr1517/.gitignore
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
import json, pathlib, shutil, time
now = time.clock_gettime(time.CLOCK_UPTIME_RAW)
path = pathlib.Path('results/localrepair25_1517_20261120/START.json')
path.write_text(json.dumps(dict(
    utc=time.strftime('%FT%TZ', time.gmtime()), awake_start=now,
    deadline_awake=now + 12600, hard_seconds=12600,
    start_disk_free_bytes=shutil.disk_usage('.').free)) + '\n')
PY
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lr1517_checks.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lr1517_run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lr1517_diagnose.py
```

The synthetic checks use seed 1517007. The repair inherits the frozen CaDiCaL seed from `sc1409_sat.py`. It makes deterministic seed and window choices, with awake-time cutoffs that can change where queries stop. [Design](DESIGN.json)
