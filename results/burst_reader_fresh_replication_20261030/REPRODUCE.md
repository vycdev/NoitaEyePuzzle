From the repository root, with Node and the configured Python 3.12 environment, one worker and one numerical thread:

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
~/eyeloop/venv/bin/python results/burst_reader_fresh_replication_20261030/verify_freeze.py
node results/burst_reader_fresh_replication_20261030/worker.cjs YOUR_NEW_STAGE 32 355100000
~/eyeloop/venv/bin/python results/burst_reader_fresh_replication_20261030/run_analysis.py YOUR_NEW_STAGE 32 355100000 results/burst_reader_fresh_replication_20261030/generated/YOUR_EMPTY_DESTINATION
```

Use an unused stage and destination. The worker's hard deadline references START.json; for a later replay, copy the whole owned tree into another task-owned destination and set that copy's START.json to the replay start, leaving frozen scientific files unchanged. The worker currently resolves repository root from its location, so the copy must remain under `results/`. Compare JSONL to the closed packet hash and tables/report to the sealed hashes. No Eye input is required. Fixture labels identify artificial histograms and score overrides; they are not legal cipher draws. The two public book files and exact transitive source files must match FREEZE.json. Bulk files are ignored and documented by GENERATED_MANIFEST.json.
