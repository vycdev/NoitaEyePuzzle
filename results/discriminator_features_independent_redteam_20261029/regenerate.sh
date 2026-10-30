#!/bin/sh
# Recreate the original seeds and physical plants, then regenerate independent tables.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
r=results/discriminator_features_independent_redteam_20261029
export PYTHONPYCACHEPREFIX="$r/generated/pycache"
p=/Users/vycdev/eyeloop/venv/bin/python
node "$r/worker.cjs" "$r/MAIN_JOBS.json" "$r/generated/main_validator_replay.jsonl" 1793320311
cmp "$r/generated/main_validator.jsonl" "$r/generated/main_validator_replay.jsonl"
"$p" "$r/split_validate.py" "$r/generated/main_validator_replay.jsonl" "$r/generated/main_ciphertext_replay.jsonl" 325100000
cmp "$r/generated/main_ciphertext.jsonl" "$r/generated/main_ciphertext_replay.jsonl"
"$p" "$r/aggregate_independent.py" "$r/generated/main_vectors.jsonl" "$r/generated/main_aggregate_replay.json"
cmp "$r/generated/main_aggregate.json" "$r/generated/main_aggregate_replay.json"
"$p" "$r/induced_windows.py" "$r/generated/main_vectors.jsonl" "$r/generated/main_induced_replay.jsonl"
cmp "$r/generated/main_induced.jsonl" "$r/generated/main_induced_replay.jsonl"
"$p" "$r/rehearse.py"
