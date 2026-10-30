# Reproduction

Run from repository root with `/Users/vycdev/eyeloop/venv/bin/python`, `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`, one process at a time. Historical lane2 inputs must match the authenticated manifest; no producer code or source factory is run.

1. Run `python results/marathon25_factorial_independent_recount_20261030/development440.py` (use the full Python path above).
2. Choose a new empty path under this task's ignored `generated/`. Run `recount440.py export PATH`, then `pilot PATH`, `full PATH`, and `compare PATH` in that order. `full` seals measurements and factorial summaries before `compare` opens producer results.
3. Repeat export, full and compare in another new path. Compare export, measurements, factorial, comparison, and report bytes. Generated files and hashes from this run are inventoried in GENERATED_MANIFEST.json.

The development rebuild was not in a new directory before the original pilot; repeating it later does not repair that historical ordering deviation. Bootstrap selection indices and producer triangle/injected397 controls are shared inputs. The main cohort must not be generated from this recount.
