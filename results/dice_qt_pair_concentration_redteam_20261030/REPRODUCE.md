# Reproduction

Use the five exact inputs and original manifests named in `AUTHENTICATION.json`, public source closures in `SOURCE_AUTH.json`, and the owner-authorized lane paths recorded there. No Eye input is used. Set Python and numerical libraries to one thread and write temporary files inside this result's ignored `generated/`. The original source, key and null factories are shared with steps 616/597; the 616 worker copy changes only its root path to accommodate the owned deeper directory. The 597 worker is the original in this checkout. These are not independent source generation. The ignored outputs and worker copies are pinned in `GENERATED_MANIFEST.json`.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
D=results/dice_qt_pair_concentration_redteam_20261030
/Users/vycdev/eyeloop/venv/bin/python -B "$D/redteam660.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/consumer_controls660.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/report_controls660.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/mutants660.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/pipeline660.py pilot"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/pipeline660.py main"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/compare660.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/strata660.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/postcheck660.py"
```

Run in a fresh owned generated directory with worker dependencies reconstructed from the 616 files listed in its worker folder and the root adjustments in the report. The worker job files and exact commands, selected trials, environment namespaces and packet counts are in `PILOT.json` and `VALIDATION.json`; deadlines in saved commands are historical, so substitute a future deadline for reproduction. The main command is intentionally blocked by the recorded strict pilot failure; the retained main was run before that omission was recognized. Preserve the failed validation comparison and do not overwrite retained receipts. Stratified bootstrap uses Python `random.Random(6602026)`, sorted `(language, string book ID)` then sorted trial IDs, one replacement draw per original trial per stratum, all arms together, 2,000 draws. The full index list is pinned in ignored `generated/bootstrap_indices.json`. Books are fixed strata, not independent literature resamples. The independent consumer reconstructs every draw from these indices.

## Continuation and final gated rerun

The retained continuation uses `complete660.py` and the `RETRY_CONTROLS.json`, `COMPLETE_PILOT.json`, `COMPLETE_VALIDATION.json`, `COMPLETE_REBUILD_FINAL.json`, and `COMPLETE_PRODUCER_CHECK_FINAL.json` receipts. The earlier incomplete attempt and its outputs remain historical. All results use the same exposed packets; this is not a fresh cohort. The final pilot times the independent rebuild and producer consumer on the preceding same-population output as a measured complete-validation charge. Its two-block seed samples are generated afresh with the listed namespaces. The final eight-block generation is separately fresh and directly rechecked.

To recreate the owned 616 worker in an empty generated directory, from the repository root run the following before the commands below. The only edits to the copied worker dependencies change `__dirname`-relative root calculation for the extra `generated/worker` directory; source, key, null and discovery functions remain shared with step 616.

```sh
D=results/dice_qt_pair_concentration_redteam_20261030
mkdir -p "$D/generated/tmp" "$D/generated/worker"
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
from pathlib import Path
import shutil
source=Path('results/dice24_five_six_floor_fresh_20261030')
target=Path('results/dice_qt_pair_concentration_redteam_20261030/generated/worker')
for name in ('worker523.cjs','source.cjs','core.cjs','k0.cjs','encoders.cjs','block_null.cjs','machines523.cjs','detector.cjs','tc109.cjs','PROTOTYPES.json','PIPELINE_INPUT_CLOSURE.json'):
    shutil.copyfile(source/name,target/name)
for name in ('worker523.cjs','source.cjs','tc109.cjs'):
    f=target/name
    f.write_text(f.read_text().replace("path.resolve(__dirname,'../..')", "path.resolve(__dirname,'../../../..')"))
PY
# Recreate the original already-exposed recount in a disposable checkout, for the
# final pilot to time the full-data comparison and reconstruction.
PYTHONPATH="$D" /Users/vycdev/eyeloop/venv/bin/python -B -c "from pipeline660 import full; full()"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/retry660.py" controls
/Users/vycdev/eyeloop/venv/bin/python -B "$D/retry660.py" pilot
/Users/vycdev/eyeloop/venv/bin/python -B "$D/retry660.py" main
cp "$D/generated/retry_main_rows.json" "$D/generated/rows.json"
/Users/vycdev/eyeloop/venv/bin/python -B "$D/complete660.py" controls
/Users/vycdev/eyeloop/venv/bin/python -B "$D/complete660.py" pilot
/Users/vycdev/eyeloop/venv/bin/python -B "$D/complete660.py" main
```

Set the one-thread environment from the previous block. Scripts enforce the original hard deadline and require an empty `generated/` for exclusive regeneration and reconstruction paths; for a later reproduction, update the deadline without changing the sampling, and preserve retained output and failure receipts. `retry_verify660.py` independently reconstructs every summary and Markdown table, replays all stored bootstrap indices, then directly replays/checks the 72 regenerated objects. The additional producer check compares 27 language/all group quantiles and placements and 108 S2 strata. `RETRY_PRODUCER_CHECK_FIRST_FAIL.json` and `RETRY_PRODUCER_FILENAME_FIX.json` preserve the distinct helper defects and their reruns. The earlier first-stage `PILOT.json` remains a failed strict gate; `COMPLETE_PILOT.json` is the later passing timing gate.
