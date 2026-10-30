# Reproduction

Run from this repository with one process and one numerical thread. Read-only source archive is `/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030/`; all output is local to this task's ignored `generated/` directory. No Eye input is used. Commands and controls will be appended as stages complete.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/controls596.py
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/extra_controls596.py
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/segment_controls596.py
```

These are preliminary controls, not permission to run the sample command: the physical full-packet sensitivity controls and other pre-pilot requirements in the report remain incomplete. The first segment fixture failed the repeat-three condition, was extended once from 30 to 32 positions, and passed on rerun.
