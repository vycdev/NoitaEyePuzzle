# Reproduction

Use Node and the supplied Python environment with NumPy/SciPy. Use the two exact source paths and hashes in `DEPENDENCIES.json`. Keep all output under this task's ignored `generated/`, and run serially with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1`. The hashes and sizes of the original files are in `GENERATED_MANIFEST.json`. A fresh owned destination, for example `results/action_prior_sensitivity_independent_replication_20261030/generated/reproduction`, must be empty.

```sh
D=results/action_prior_sensitivity_independent_replication_20261030
mkdir "$D/generated/reproduction"
git show 8b158e2e:results/reader_bursts_independent_redteam_20261029/engine.cjs > "$D/generated/original_engine.cjs"
git show 8b158e2e:results/reader_bursts_independent_redteam_20261029/engine_corrected.cjs > "$D/generated/original_engine_corrected.cjs"
node "$D/factory_check.cjs"
node "$D/trace_check.cjs"
node "$D/core_trace_check.cjs"
node "$D/physical_mutations.cjs"
node "$D/export.cjs" write 378010000 128 "$D/generated/reproduction/pilot.jsonl"
node "$D/export.cjs" write 378100000 2000 "$D/generated/reproduction/main.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/finalize.py" "$D/generated/reproduction/main.jsonl" "$D/generated/reproduction/main.json" 2000
node "$D/recount.cjs" "$D/generated/reproduction/main.jsonl" "$D/generated/reproduction/main.json"
node "$D/spectra_check.cjs" "$D/generated/reproduction/main.jsonl" "$D/generated/reproduction/main.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/bootstrap_verify.py" "$D/generated/reproduction/main.jsonl" "$D/generated/reproduction/main.json" 2000
/Users/vycdev/eyeloop/venv/bin/python "$D/report.py" "$D/generated/reproduction/main.jsonl" "$D/generated/reproduction/main.json" "$D/generated/reproduction/main.md"
/Users/vycdev/eyeloop/venv/bin/python "$D/opportunities.py" "$D/generated/reproduction/main.jsonl" "$D/generated/reproduction/opportunities.json"
```

Compare with the corresponding manifest hashes. The main exporter itself computes independent gather and inverse-location states on every tick, verifies their outputs and decode round trips, and rejects doubles. `fixtures.py` and `calibration.py` use the recorded `generated/dev.jsonl`, which can be recreated using `node "$D/export.cjs" write 378000000 2 "$D/generated/dev.jsonl"`; calibration creates 100 serialized fixed-margin plants and identical-arm controls. `postcompare.cjs` is a post-seal check requiring the completed step 352 source files in lane 13. The report and table hashes were sealed before that access.
