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
