# Reproduction

Run from repository root, with the lane 3 authenticated generated files at the exact paths recorded in `AUTHENTICATION.json`. Python standard library and Node are used; all jobs are sequential. The original commit-pinned tracked inputs and public source files must match the recorded hashes. The synthetic data are already exposed; this is a descriptive replay, not a fresh experiment.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
python3 results/dp24_prototype_leverage_20261030/audit700.py
python3 results/dp24_prototype_leverage_20261030/controls700.py
python3 results/dp24_prototype_leverage_20261030/harness700.py
python3 results/dp24_prototype_leverage_20261030/faults700.py
python3 results/dp24_prototype_leverage_20261030/allocation_control700.py
python3 results/dp24_prototype_leverage_20261030/synthetic_timing700.py
python3 results/dp24_prototype_leverage_20261030/pilot700.py
python3 results/dp24_prototype_leverage_20261030/forecast700.py
# Check FORECAST.json fit is true before continuing.
python3 results/dp24_prototype_leverage_20261030/census700.py
python3 results/dp24_prototype_leverage_20261030/reconstruct700.py
python3 results/dp24_prototype_leverage_20261030/render700.py
python3 results/dp24_prototype_leverage_20261030/verify_detail700.py
```

For seed replay, populate an empty `results/dp24_prototype_leverage_20261030/generated/factory/` with the 14 files named in `GENERATED_MANIFEST.json` from `results/dice_parity_lock_20261030/`; substitute `process.cwd()` for `path.resolve(__dirname,'../..')` in `source.cjs`, `tc109.cjs` and `worker662.cjs`. Remove only a prior owned `generated/regeneration.jsonl` if rerunning the exclusive-create replay. Then run:

```sh
EDIT_NAMESPACE=662000000 NOITA_DATA_ROOT="$PWD" PYTHONDONTWRITEBYTECODE=1 python3 results/dp24_prototype_leverage_20261030/regen700.py
```

The explicit deadline argument to the factory is a nonhistorical sentinel; the controller owns the task deadline. The initial missing-root adapter and omitted namespace failures are documented in the note, with the latter output retained and hashed. `nice` was refused by the sandbox; no workaround or machine setting change was attempted.
