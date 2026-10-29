# Reproduction and closed artifacts

Run from the lane root with the authorized pinned lane-1 source tree in PREMAIN_SEAL.json. Use a fresh owned generated destination; never invoke the historical drivers. All below run serially; set `EDIT_NAMESPACE=271000000`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`, `UV_THREADPOOL_SIZE=1`, and set `TMPDIR` to this task's generated directory. Use Node `--single-threaded --v8-pool-size=1` and Python `/Users/vycdev/eyeloop/venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1`. Run the shell setup below before the commands; the paths assume this repository as the current directory.

```sh
R=results/lf4_block_null_detector_sensitivity_20261029
export EDIT_NAMESPACE=271000000 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/$R/generated"
node --single-threaded --v8-pool-size=1 "$R/fixtures.cjs" > "$R/generated/fixtures_new.json"
node --single-threaded --v8-pool-size=1 "$R/production.cjs" pilot "$R/generated/pilot_new.jsonl"
node --single-threaded --v8-pool-size=1 "$R/rebuild.cjs" "$R/generated/pilot_new.jsonl" "$R/generated/pilot_new_rebuild.json"
/Users/vycdev/eyeloop/venv/bin/python "$R/physical_check.py" "$R/generated/pilot_new.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$R/witness_check.py" "$R/generated/pilot_new.jsonl"
node --single-threaded --v8-pool-size=1 "$R/production.cjs" main "$R/generated/main_new.jsonl"
node --single-threaded --v8-pool-size=1 "$R/rebuild.cjs" "$R/generated/main_new.jsonl" "$R/generated/main_new_rebuild.json"
/Users/vycdev/eyeloop/venv/bin/python "$R/physical_check.py" "$R/generated/main_new.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$R/witness_check.py" "$R/generated/main_new.jsonl"
node --single-threaded --v8-pool-size=1 "$R/production.cjs" replay "$R/generated/replay_new.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$R/pair_replay_check.py" "$R/generated/main_new.jsonl" "$R/generated/replay_new.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$R/summarize.py" "$R/generated/main_new_rebuild.json" > "$R/generated/summary_new.json"
/Users/vycdev/eyeloop/venv/bin/python "$R/union_audit.py" "$R/generated/main_new.jsonl" > "$R/generated/union_new.json"
```

All created destinations use exclusive creation for packet/summary record files. The first pilot and fixtures were corrected before the sealed pilot; they are retained in ignored generated data. The production and replay packet bytes are deterministic; seal metadata includes run time and therefore need not match across runs. `GENERATED_MANIFEST.json` inventories the actual closed local data with SHA-256 and byte sizes; the main and replay record seals are also included there. `SUMMARY.json` is the compact full 16-parent result and `UNION_AUDIT.json` is the separately labelled post-seal union clarification. `PREMAIN_SEAL.json` pins the preproduction code and source inputs. No claims require external posts or access to Eye arrays.
