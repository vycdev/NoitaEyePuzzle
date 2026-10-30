# Reproduce the failed control

Use the owner's Python 3.12 environment, Node (recorded run: v24.21.0) and clang++ (C++17). No package installation is needed. Set `PYTHONDONTWRITEBYTECODE=1`, numerical thread variables to 1, and `TMPDIR`/`XDG_CACHE_HOME` to this task's ignored `generated/` directory. `INPUT_PINS.json` lists the exact public/synthetic closure copied from step 532; `restore.py` authenticates and copies it only into this task. No Eye input is required for any completed work.

The original command was:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_repeat_incremental_statistic_20261030/pipeline.py rehearsal
```

It exits unsuccessfully with `Error: NULL_CAP` in the positive fixture's protected shuffle. Historical output directories are exclusive-create and must be preserved; do not run the original command over them. To reproduce the failure in a fresh ignored directory from the serialized fixtures, use `replay_failure.py` below. Its independent construction of the fixtures verifies byte identity with the saved exporter input before repeating the same route. It expects a failure, never changes the scientific verdict, and does not access the source factory or Eye cache.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_repeat_incremental_statistic_20261030/replay_failure.py replay-001
```

`closeout.py` records the binding failure, explains the fixed fixture using the independent C++ counter, and rebuilds only the failed-control report from serialized rows. Its existing output directory is preserved. `REBUILD.json` certifies that specific empty-directory rebuild; it is not a statistic, bootstrap, fault-suite or confirmation PASS.

The 32-group dose arms at namespaces 541100000+, 541200000+ and 541300000+ were never generated. The actual statistic exporter, worker and planned synthetic-stage implementation are preserved as written at the failure, without a post-failure patch to earn a pass. No Eye-reading routine was executed or released.
