# Reproduction

Use a fresh isolated checkout with this task's `generated/` initially absent. The authenticated 632 confirmation jobs, packets and scores must exist at `/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/confirmation/`; the nine pinned public books are copied read-only from that clone's `generated/public/` by `setup649.py`. No other clone is written. The named 84 code pins are checked against commit 50a3a0b0. Python 3.12, NumPy and Node are required. The copied `worker649.cjs` is the 632 generator with only path/read-boundary adaptation; source, key and both canonical passage implementations remain shared. All other counters here are task-local. Numeric threading is set to one; execute serially. On a later replay set the new time anchor below; elapsed times and clock records naturally differ. Preserve the committed receipts before replay.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 EDIT_NAMESPACE=632000000
export CENSUS_START="$(date -u +%Y-%m-%dT%H:%M:%S+00:00)"
D=results/r63_triangle_sensitivity_census_20261030
export NOITA_DATA_ROOT="$PWD/$D/generated/public"
/Users/vycdev/eyeloop/venv/bin/python "$D/setup649.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/census649.py"
node --single-threaded --v8-pool-size=1 "$D/regenerate649.cjs" "$D/generated/cert_jobs.json" "$D/generated/cert_packets.jsonl"
node --single-threaded --v8-pool-size=1 "$D/regenerate649.cjs" "$D/generated/extra_jobs.json" "$D/generated/extra_packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/controls649.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/pilot649.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/main649.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/verify649.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/floors649.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/rebuild649.py"
```

Check the recorded pilot forecast before main. The original pilot's forecast has the explicit qualification in the report: it used an allowance for some checks instead of timing them. `main649.py` writes its independent summary before the published-count comparison; verification reads producer scores only afterward. Compare canonical numerical content and Markdown; clock, elapsed and input path receipts need not match. `GENERATED_MANIFEST.json` covers original ignored bulk, including the public copies, seed-reconstructed packets, rows and block-level losses.
