# Step102 reproduction

Python: `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12); Node and the existing scipy installation. No installs or network required. Set every OMP/BLAS/MKL/VECLIB/NUMEXPR/UV pool to1; the controller does this before imports. All writes are inside this task directory. Cross-clone paths are exact and read-only, listed in PROTOCOL.inputs/pins. Generated files authenticate via their original manifests. Saved main files are present: no regeneration fallback was used.

Exact executed stage commands, from repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py eye
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py cohorts
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py pilot
# The preceding original pilot aborts on the recorded prefix-field assertion.
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py record
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py main
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py validate
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/deliver.py
```

These are write-once research commands, not an overwrite-in-place recipe. Preserve the delivered protocol, correction, receipts and bulk before any authorized fresh execution. The source's frozen START must not be extended to restart this bounded run. For a later synthetic replay, use a separately named output adapter and clock under new direction; use cached Eye arrays for arithmetic validation, without another raw Eye read. Original protocol SHA includes timestamps and paths; do not expect a fresh freeze to reproduce that SHA. The recorded bytes verify directly.

The correction only reconstructs the36-element prefix vector from the frozen opening matrix; no score/seed/rule changes. Expected outputs:15 cohorts×256=3,840 plants;60 exact saved-packet oracles; false positives8/16 and positive naming7/8; MAIN NOT RUN / too weak to tell;17 independently audited packets×14 definitions, exact S2 and max scalar error3.872457909892546e-13. All pseudo-Eye selection trials and positive targets/donors are committed in PILOT_SELECTION/PILOT. All original source and input hashes are in PROTOCOL; task-local ignored file hashes are in GENERATED_MANIFEST.

`deliver.py` merely renders reports/manifests from receipts and can be rerun without scoring. The independent validator imports no production statistic code. Closure/passages/readability detectors are never called. No readable Eye text can be produced by these cut statistics; no recovery-gate credit.
