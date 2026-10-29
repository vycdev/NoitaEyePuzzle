# Reproduction

Run from lane10 root with the step121 lane2 files and the nine protocol-pinned source-clone books available. All commands are serialized; do not overwrite the historical files. The frozen implementation deliberately retains the reported control and stratum metadata defects, and reproducing it cannot make the map accepted.

```sh
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle UV_THREADPOOL_SIZE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
node results/be_rate_length_map_20261029/worker.cjs replay results/be_rate_length_map_20261029/generated/replay.jsonl
node results/be_rate_length_map_20261029/worker.cjs pilot results/be_rate_length_map_20261029/generated/pilot.jsonl
node results/be_rate_length_map_20261029/controls.cjs results/be_rate_length_map_20261029/generated/pilot.jsonl results/be_rate_length_map_20261029/generated/controls.jsonl
/Users/vycdev/eyeloop/venv/bin/python results/be_rate_length_map_20261029/validate.py pilot
node results/be_rate_length_map_20261029/worker.cjs main results/be_rate_length_map_20261029/generated/main.jsonl
/Users/vycdev/eyeloop/venv/bin/python results/be_rate_length_map_20261029/validate.py main
/Users/vycdev/eyeloop/venv/bin/python results/be_rate_length_map_20261029/finalize.py
node results/be_rate_length_map_20261029/late_control_audit.cjs results/be_rate_length_map_20261029/generated/pilot.jsonl results/be_rate_length_map_20261029/generated/late_controls_audit.jsonl
```

The output commands use exclusive-create files: remove or move only the task's existing generated outputs before regenerating. Historical packet and score files are read-only; their hashes are pinned in step121's GENERATED_MANIFEST.json. `audit_aggregates.py` reproduces the original flawed audit and must not be treated as proof that edit-missing counts are correct. `AGGREGATION_MISMATCH.json` records the independent correction without modifying frozen results.
