# Reproduction

Run from the repository root with `/Users/vycdev/eyeloop/venv/bin/python` and all numerical thread pools set to 1. The exact lane-2 inputs and hashes in INPUT_FREEZE.json are required. No producer controller or scorer is executed. Generated contents are ignored by git.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/structured_key_pilot_lag_independent_recount_20261030/recount421.py preflight
/Users/vycdev/eyeloop/venv/bin/python results/structured_key_pilot_lag_independent_recount_20261030/recount421.py export
/Users/vycdev/eyeloop/venv/bin/python results/structured_key_pilot_lag_independent_recount_20261030/recount421.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/structured_key_pilot_lag_independent_recount_20261030/recount421.py measure
/Users/vycdev/eyeloop/venv/bin/python results/structured_key_pilot_lag_independent_recount_20261030/compare421.py first
/Users/vycdev/eyeloop/venv/bin/python results/structured_key_pilot_lag_independent_recount_20261030/compare421.py rebuild
```

The timing fields in PILOT_CHECK and MEASUREMENT_SEAL will vary; the sealed hashes for export, measurements, summary and prose and the files under first/ and rebuild/ are deterministic. `compare421.py` reads producer numerical products only after the measurement seal exists and checks their pins. The input export preserves only id, trial, language, derived parent and S. The source does not explicitly provide parent identity; `_NULL` is linked to the same trial and the unsuffixed arm by the frozen convention. The comparison adapter was written after measurement seal when the producer schemas were opened; the generic comparator and its status branches were tested before the pilot. The final extended Markdown table renderer was also added after the pilot; the earlier numerical prose and aggregation were tested before it. Consequently the physical and abstract fixtures exercised the pre-pilot prose, not the later extended Markdown table renderer.
