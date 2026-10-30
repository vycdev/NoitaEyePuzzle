# Reproduction

Use this checkout with the authenticated public books and source closures from steps 616 and 597. The QT bulk input lives in lane 7 as recorded in AUTHENTICATION.json. No Eye input is needed. `census641.py` contains both independent pair reducers and the actual report/bootstrap consumers; it has the original run's fixed hard-stop timestamp and creates exclusive output directories, so do not rerun it over the retained run. The ignored `generated/rows.json` and all other bulk have sizes and hashes in GENERATED_MANIFEST.json. Pair indices are lexicographic combinations of the nine documented roles. The copied 616 producer and physical implementations are named locally; the producer's original allowed input closure applies, with this owned directory permitted by its existing `__dirname` check.

The recorded pilot and validation commands, IDs and comparison results are in PILOT.json and VALIDATION.json. To reproduce the eight-block seed regenerations into fresh owned paths, first reconstruct their job files using the trials in VALIDATION.json, then run the following with an unused output directory and a future UNIX deadline. The 616 job list is the subset of authenticated main.jobs.json for those trials; the QT job object is `{"trials": [the eight QT trials], "stage": "main"}`. `EDIT_NAMESPACE` and `NOITA_DATA_ROOT` must be set exactly as shown; the `wx` packet output must not exist.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export NOITA_DATA_ROOT="$PWD"
D=results/dice_qt_pair_concentration_census_20261030
mkdir -p "$D/generated/reproduce_dice" "$D/generated/reproduce_qt" "$D/generated/tmp" "$D/generated/cache"
export TMPDIR="$PWD/$D/generated/tmp" XDG_CACHE_HOME="$PWD/$D/generated/cache"
/Users/vycdev/eyeloop/venv/bin/python -B -c 'import json,pathlib; d=pathlib.Path("results/dice_qt_pair_concentration_census_20261030"); v=json.loads((d/"VALIDATION.json").read_text())["regeneration"]; jobs=json.loads(pathlib.Path("results/dice24_five_six_floor_fresh_20261030/generated/main.jobs.json").read_text()); (d/"generated/reproduce_dice/jobs.json").write_text(json.dumps([j for j in jobs if j["trial"] in v[0]["trials"]])); (d/"generated/reproduce_qt/jobs.json").write_text(json.dumps({"trials":v[1]["trials"],"stage":"main"}))'
EDIT_NAMESPACE=523000000 node --single-threaded --v8-pool-size=1 "$D/worker523.cjs" "$D/generated/reproduce_dice/jobs.json" "$D/generated/reproduce_dice/packets.jsonl" "$(($(date +%s)+3600))"
EDIT_NAMESPACE=597000000 node --single-threaded --v8-pool-size=1 results/qt_locked_cells_independent_replication_20261030/generate597.cjs "$D/generated/reproduce_qt/jobs.json" "$D/generated/reproduce_qt/packets.jsonl"
```

For exact comparison, index the saved main packets by `(trial,id)`, compare complete parsed packet objects, use `physical641.verify` for DICE originals, `census641.nullcheck` for DICE nulls, `inverse641.codec` for QT originals, and compare `raw1` and `raw2` over each nine-body `S`. The original run additionally compared every archived S2 and opportunity receipt and rebuilt all summaries from the independent recount. The [postcheck](POSTCHECK.json) describes controls that were completed after the exposed pilot and therefore cannot be treated as pre-pilot controls.
