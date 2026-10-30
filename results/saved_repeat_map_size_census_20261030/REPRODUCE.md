# Reproduction

From the repository root, provide the authenticated ignored lane 12 main files at the absolute paths in AUTHENTICATION.json and the pinned step 598 source files. The scripts read those originals only. The main and replay commands create or replace files only under this task's `generated/`; the empty rebuild requires deleting or moving that task-owned `generated/independent_rebuild` directory first. These commands reproduce the computations, not their original control ordering. No Eye inputs are required.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python -c "import sys,datetime;sys.path.insert(0,'results/saved_repeat_map_size_census_20261030');import census as c;c.START=datetime.datetime.now(datetime.timezone.utc);a=c.authenticate();c.controls();c.summary_controls();c.pilot(a);c.replay(a);c.runmain(a);c.supplemental();c.receipts()"
/Users/vycdev/eyeloop/venv/bin/python -c "import sys,datetime,runpy;sys.path.insert(0,'results/saved_repeat_map_size_census_20261030');import census as c;c.START=datetime.datetime.now(datetime.timezone.utc);runpy.run_path('results/saved_repeat_map_size_census_20261030/rebuild.py',run_name='__main__')"
/Users/vycdev/eyeloop/venv/bin/python -c "import sys,datetime;sys.path.insert(0,'results/saved_repeat_map_size_census_20261030');import census as c;c.START=datetime.datetime.now(datetime.timezone.utc);c.receipts()"
```

The command overrides the original run’s hard-coded start in memory. The shared detector is unmodified; `replay_worker.cjs` and `replay_machines.cjs` are owned copies adapted only to the task directory. Results whose timestamps, elapsed times or absolute paths differ need not be byte-identical. The bootstrap uses seed 631000 and 2,000 language/book-stratified whole-block resamples. The receipt manifest describes ignored local artifacts, not committed bulk inputs.
