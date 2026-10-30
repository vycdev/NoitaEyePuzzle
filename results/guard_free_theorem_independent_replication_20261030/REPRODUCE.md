# Reproduction

Run from the repository root with one numerical thread, Python 3.12 and `PYTHONDONTWRITEBYTECODE=1`. All inputs are synthetic; hashes of the committed step599 definition documents and construction reference are in INPUT_HASHES.txt. These programs do not import producer code. Only remove the task-owned `generated/independent_rebuild` directory before a repeat; the consumer requires that output directory to be absent.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/study.py tapes
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/controls.py
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/extra_controls.py
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/study.py match
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/study.py paths
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/serialize.py
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/rebuild.py
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/replay_witnesses.py
/Users/vycdev/eyeloop/venv/bin/python results/guard_free_theorem_independent_replication_20261030/finalizer.py
```

The manifest records the exact retained generated files and SHA-256; elapsed-time fields may vary on reproduction. The initial exploratory output copies document the sequencing issue; they are not needed by the rebuild. Generated path records are all panel paths, not sampled records. The historical step599 controls need not be run and no step611 data is used.
