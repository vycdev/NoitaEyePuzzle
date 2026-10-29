# Step320 reproduction

This delivered run stops at the failed pilot. Do not call `freeze_main`, `train`,
`test`, `freeze_final.py` or `finalize.py`: the explicit pilot stop rule forbids
those stages. No FINAL_SEAL or Eye lock exists in this run.

Python3.12, numpy2.x/scipy, Node, one serial worker. Install nothing. Set all
OPENBLAS/OMP/MKL/VECLIB/NUMEXPR thread counts and UV_THREADPOOL_SIZE to1.
Use `/Users/vycdev/eyeloop/venv/bin/python` (the shell has no `python` alias).
The writable directory is only this task's result directory and two named notes.
Public foreign factory/corpus paths are frozen in ACCESS.json/INPUTS.json and read-only.

In a fresh task-output copy, preserving the exact code and START/ACCESS settings:

```sh
PY=/Users/vycdev/eyeloop/venv/bin/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export PYTHONDONTWRITEBYTECODE=1
$PY results/discriminator_ceiling_20261029/seal.py
$PY results/discriminator_ceiling_20261029/study.py pilot
$PY results/discriminator_ceiling_20261029/audit.py
$PY results/discriminator_ceiling_20261029/context_audit.py
$PY results/discriminator_ceiling_20261029/report.py
```

Output creation is exclusive and intentionally refuses to replace original receipts.
Factory stochastic streams are deterministic. Namespace320000000 uses32 balanced
groups; K0-independent uses each group seed+9,000,000. Labels are not permuted
posthoc. Each learner's second arm is positive. The nested CV split and full
prediction arrays/settings are retained in PILOT.json. Source texts and keys stay
in ignored generated packets; their SHA256/size manifests are committed.

The Python physical counter is copied from312 and extended only for published LF3.
The canonical card reference is copied from172, used solely for mechanical audits.
Runtime closure has one explicitly documented limitation: declared lazy
marathon7_encoders is hashed only in the closed runtime manifest, not INPUTS.

Stage1 precheck failures on zero-opportunity literal fixtures were fixed before
the feature seal or any population draw. No scientific sample or gate was rerun.
Prepared later-stage code was never executed and is not claimed as validated.
