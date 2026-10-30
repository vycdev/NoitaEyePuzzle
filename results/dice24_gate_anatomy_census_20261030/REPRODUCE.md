# Reproduce

The authenticated original input is the exact lane-10 `generated/main.jsonl` named in AUTHENTICATION.json, not a search through that clone. Its hash must match the step-616 manifest. The source/key/null generator dependencies are task-local copies of the pinned 616 code, with the original allowlist and no change to the sampler; the independent measurements are in anatomy634.py, and the validation recount is in slow_graph634.py. The saved exposed main cohort is used, not step 633.

Run from the repository root with the Python 3.12 environment and Node installed. Use a fresh empty `generated/` directory; preserve or move an existing directory before starting. Set the start to the current UTC epoch when reproducing later, so that the same three-hour deadline applies to the new run. The pilot and validation regeneration output directories must not already exist.

```sh
mkdir -p results/dice24_gate_anatomy_census_20261030/generated/tmp results/dice24_gate_anatomy_census_20261030/generated/cache
export STEP634_START="$(date -u +%s)"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_gate_anatomy_census_20261030/execute634.py
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_gate_anatomy_census_20261030/validate_slow634.py
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_gate_anatomy_census_20261030/role_check634.py
```

Rebuild from the serialized own rows by importing `anatomy634` and calling `writer(json.loads((G/'measurements.json').read_text()), G/'new_empty_output')`; compare `tables.json` and `report.md` to `generated/full/`. The worker regenerates the pilot and validation blocks directly from original job seeds into empty task-local output directories and compares complete packets and fresh measurements. The full packet file itself is not copied to this lane. Checksums of retained generated files are in GENERATED_MANIFEST.json; source dependency hashes are in ALLOWLIST.json.
