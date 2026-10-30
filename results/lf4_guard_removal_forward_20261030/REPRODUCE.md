# Reproduction

Use a checkout with the pinned dependencies in INPUT_AUDIT, and an empty task-local generated directory. All generated paths below must be absent before generation; output writers use exclusive creation for packets. The adapter and public books are shared replay dependencies. Set one numerical thread and use the absolute Python executable.

```sh
export EDIT_NAMESPACE=627000000 NOITA_DATA_ROOT="$PWD" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
D=results/lf4_guard_removal_forward_20261030
mkdir -p "$D/generated"
node --single-threaded --v8-pool-size=1 "$D/toys627.cjs" "$D/generated/toys.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/control627.py" "$D/generated/toys.jsonl"
node --single-threaded --v8-pool-size=1 "$D/instrument627.cjs" "$D/generated/instrument.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/rehearse627.py" "$D/generated/instrument.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/reducer_controls627.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/power627.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/simulation627.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/jobs627.py"
node --single-threaded --v8-pool-size=1 "$D/generate627.cjs" "$D/generated/pilot_jobs.json" "$D/generated/pilot_packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/process627.py" "$D/generated/pilot_packets.jsonl" "$D/generated/pilot_rows.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/report627.py" "$D/generated/pilot_rows.jsonl" "$D/generated/pilot_report.json" "$D/generated/pilot_report.md"
/Users/vycdev/eyeloop/venv/bin/python "$D/bootstrap627.py" "$D/generated/pilot_rows.jsonl" "$D/generated/pilot_bootstrap.json"
node --single-threaded --v8-pool-size=1 "$D/generate627.cjs" "$D/generated/main_jobs.json" "$D/generated/main_packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/process627.py" "$D/generated/main_packets.jsonl" "$D/generated/main_rows.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/report627.py" "$D/generated/main_rows.jsonl" "$D/generated/main_report.json" "$D/generated/main_report.md"
/Users/vycdev/eyeloop/venv/bin/python "$D/bootstrap627.py" "$D/generated/main_rows.jsonl" "$D/generated/main_bootstrap.json"
```

Validation jobs are the first eight interleaved main IDs, stage `main`, as recorded in the generated manifest. Generate those into a new `generated/validation_packets.jsonl`, then run `node --single-threaded --v8-pool-size=1 "$D/discovery627.cjs" "$D/generated/validation_packets.jsonl"` and `/Users/vycdev/eyeloop/venv/bin/python "$D/validate627.py"`. The latter compares rebuilt tables to the committed final reports and independently recounts the regenerated carriers. For original historical proposal counts, inspect the saved packet rows; key factories do not expose individual failed proposals.
