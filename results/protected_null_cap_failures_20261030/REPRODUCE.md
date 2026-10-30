# Reproduction of completed preflight only

From the repository root, with the pinned 646 ignored `generated/main.jsonl` present:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/protected_null_cap_failures_20261030/bounds664.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/protected_null_cap_failures_20261030/sensitivity664.py
node --single-threaded --v8-pool-size=1 results/protected_null_cap_failures_20261030/compare664.cjs results/dice24_corner_forward_replication_v2_20261030/generated/main.jsonl results/protected_null_cap_failures_20261030/generated/reproduced_comparison.json
```

Elapsed timings vary; outputs, receipts, random call counts and trajectory digests must match. The serialized sensitivity population is a fixed fixture, not a cohort. The job maps are provisional; no pilot or main has been run and no final runner has been sealed.
