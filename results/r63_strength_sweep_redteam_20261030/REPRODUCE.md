# Reproduce the completed prechecks

Run from the repository root using one numerical thread. These commands require the authenticated step 651 generated files in lane 10 and write only under this task's generated directory. Run in a fresh checkout or remove only this task's ignored generated directory first. The dependency closure and all copied files are checked against the committed 651 manifest. The control generator is shared with 651; none of its codec, reducer or report functions is imported by the independent Python scientific route.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/r63_strength_sweep_redteam_20261030/precheck678.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_strength_sweep_redteam_20261030/auth_closure678.py
```

For control regeneration, create `generated/control/jobs.json` with arms K0 and R_3_3 through R_8_3 in that order for trials 651900006 and 651900000, each with stage `control`; use an empty `generated/control/packets.jsonl` destination. Set `EDIT_NAMESPACE=651000000`, `NOITA_DATA_ROOT` to this task's `generated/closure/generated/public` absolute path, `TMPDIR` and `XDG_CACHE_HOME` to its `generated` directory, then invoke `node --single-threaded --v8-pool-size=1 generated/closure/produce651.cjs JOBS PACKETS DEADLINE_UNIX` with absolute paths and an appropriate future deadline. Authenticate and copy `generated/control/rows.jsonl` from lane 10 against the committed generated manifest as `generated/control/rows651.jsonl`. Then run, from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/r63_strength_sweep_redteam_20261030/controls678.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_strength_sweep_redteam_20261030/counter_controls678.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_strength_sweep_redteam_20261030/discovery_controls678.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_strength_sweep_redteam_20261030/compare_controls678.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_strength_sweep_redteam_20261030/consumer_controls678.py
```

These commands reproduce only the completed controls, not a release-ready or complete replication. They do not authorize pilot or main.
