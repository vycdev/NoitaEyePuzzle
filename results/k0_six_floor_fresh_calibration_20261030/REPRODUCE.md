# Reproduction

Run from the repository root, with the same authorized lane-2 input paths and nine public books present. `406_INPUT_CLOSURE.json`, `406_CORE_SEAL.json`, and `406_SAMPLER_SEAL.json` identify the exact required upstream bytes; setup verifies the originals before copying. Python is `/Users/vycdev/eyeloop/venv/bin/python`, with SciPy, and Node is on PATH. Temporary data and caches stay under this task's ignored `generated` directory. Start from an empty task-owned `generated` directory; do not clear any other directory. Preserve the committed START.json only as the original clock record; for a fresh replay give START.json a current UTC start before running, as timestamps are excluded from deterministic comparisons.

```
/Users/vycdev/eyeloop/venv/bin/python results/k0_six_floor_fresh_calibration_20261030/setup424.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_six_floor_fresh_calibration_20261030/calibrate424.py preflight
/Users/vycdev/eyeloop/venv/bin/python results/k0_six_floor_fresh_calibration_20261030/calibrate424.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/k0_six_floor_fresh_calibration_20261030/calibrate424.py main
/Users/vycdev/eyeloop/venv/bin/python results/k0_six_floor_fresh_calibration_20261030/extra_controls424.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_six_floor_fresh_calibration_20261030/rebuild424.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_six_floor_fresh_calibration_20261030/deliver424.py
```

`GENERATED_MANIFEST.json` records hashes of deterministic bulk, with main/pilot seals and freeze files providing the original commitments. Compare against preserved copies before rerunning, since scripts recreate the receipts. The stage names used as generator inputs are fixed; rebuild uses separate empty directories but the original stage tags. `extra_controls424.py` documents the controls completed after the pilot, which cannot retroactively satisfy a pre-pilot requirement.
