# Reproduction and scope

Use only the authenticated 644 `generated/main/{jobs.json,packets.jsonl,rows.jsonl}` in the lane-1 clone and its committed manifest and factory closure. Their exact byte sizes and hashes are in `AUTHENTICATION.json`. The task's `generated/` is ignored: preserve it before reproducing, then start with an empty owned `generated/`. `setup672.py` copies the committed 644 closure and nine public source files into owned storage and selects the eight fixed trials in `PILOT_FREEZE.json`. `audit672.py` verifies the closure and all saved original key hashes. No Eyes or private inputs are required.

Run sequentially, one worker and one thread, from this repository root:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/setup672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/anatomy672.py controls
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/control672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/pilot672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/main672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/validate672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/consumer672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/audit672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/endpoint672.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/details672.py
```

The two regeneration calls in `pilot672.py` and `validate672.py` execute `node --single-threaded --v8-pool-size=1 generated/worker621.cjs JOBS OUTPUT DEADLINE` with `EDIT_NAMESPACE=644000000` and `NOITA_DATA_ROOT`, `TMPDIR`, and `XDG_CACHE_HOME` pointing inside this task's `generated/`. The exact pilot job list comes from the saved main jobs and `PILOT_FREEZE.json`; event jobs are the saved main jobs whose trial appears in the sealed qualifying intervals, excluding pilot overlaps. Each job retains the original `trial`, `stage`, arm and null flag; those seeds and the authenticated factory define the packet, source, key and null. Node's deadline is a runtime guard, not a random seed. Packet equality is complete JSON equality; interval equality is checked separately.

The final consumer was written after the exposed census, unlike the required pre-pilot full-consumer order. Its successful independent reconstruction does not retroactively cure that ordering. This is a descriptive, exposed finite census, not a blind test or a new experiment.
