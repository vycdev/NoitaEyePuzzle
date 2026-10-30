# Reproduction

Requires the six authenticated main files at the exact lane-12 and lane-7 paths in AUTH.json, plus the public source and code dependencies in INPUTS.json and the step 597 reproduction notes. All are old exposed cohorts. The 598 replay worker and its machine are task-local copies; passage discovery and producer source/key factories are shared dependencies. Do not write to the other lanes. Start with an empty owned generated directory. Run sequentially with one worker:

```sh
D=results/triangle_near_miss_census_20261030
mkdir -p "$D/generated"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1 NOITA_DATA_ROOT="$PWD"
python3 "$D/controls614.py"
python3 "$D/run614.py" pilot
python3 "$D/run614.py" main
python3 "$D/prepare614.py"
EDIT_NAMESPACE=582000000 node --single-threaded --v8-pool-size=1 -e 'require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)' "$PWD/$D/worker614.cjs" "$PWD/$D/generated/replay598_jobs.json" "$PWD/$D/generated/replay598_packets.jsonl" 1999999999
EDIT_NAMESPACE=597000000 node --single-threaded --v8-pool-size=1 results/qt_locked_cells_independent_replication_20261030/generate597.cjs "$D/generated/replay597_jobs.json" "$D/generated/replay597_packets.jsonl"
python3 "$D/validate614.py"
```

Replay destinations must not already exist. Compare canonical JSON rather than timings, IO receipts or path text. Main writes bulk rows to generated and compact results to the result directory; validation reconstructs the tables in empty owned storage and compares regenerated packets. The control plant is row-level, not a complete physical planted packet; therefore the pre-pilot full-pipeline sensitivity requirement was not met and the full census should not be treated as having passed the specified gate.
