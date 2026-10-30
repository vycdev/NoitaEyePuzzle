# Continuation reproduction

The continuation used one numerical worker and ran, from the repository root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 results/three_family_fresh_lag_windows_20261030/continuation_375.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 results/three_family_fresh_lag_windows_20261030/continuation_counter_375.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1 python3 results/three_family_fresh_lag_windows_20261030/reproduce_375.py
```

The first command requires the owned ignored `generated/continuation_375` destination to be absent and writes its continuation freeze and receipts; it validates its original frozen-code pins and compares the first two numerical outputs to the retained original pre-pilot fixtures. The second command requires an absent `generated/reproduction` destination. Both are tied to the original dependency paths; the fixture script enforces the original three-hour cap, so it is not a future wall-clock-independent replay command. The report and original study code were not modified. The first command's artificial vectors do not assert physical witnesses; the second repeats the frozen physical finalizer and independent counters on all original packets and nulls.

The counter fixture command likewise requires an absent `generated/continuation_counter_375` and writes its own sealed helper and receipts. It exercises both existing lag counters from artificial nine-body carriers before the serialized fixture finalizer, unchanged report and empty-destination rebuild.
