# Reproduction

Run from the repository root on the pinned Mac environment, with Python 3.12, NumPy, SciPy and Node, using one numerical thread. The `FACTORY_PINS.json` paths and hashes must be present; the earlier source controls additionally read the named completed lane 6 and lane 8 synthetic streams. Do not read Eye inputs. All generated paths must first be absent, including the rebuild directory. Preserve the original outputs elsewhere before any independent rerun.

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
/Users/vycdev/eyeloop/venv/bin/python results/lag_deviance_predictive_calibration_20261030/calibrate594.py controls
/Users/vycdev/eyeloop/venv/bin/python results/lag_deviance_predictive_calibration_20261030/calibrate594.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/lag_deviance_predictive_calibration_20261030/calibrate594.py main
/Users/vycdev/eyeloop/venv/bin/python results/lag_deviance_predictive_calibration_20261030/calibrate594.py rebuild
```

Pilot runtime gate references the recorded start time, so a later reproduction should independently inspect timings rather than interpret that historical gate as a new deadline. `BULK_MANIFEST.json` records ignored packets, jobs and fixed simulated reference arrays. The frozen code writes owned results and appends a clock record; preserve originals first.
