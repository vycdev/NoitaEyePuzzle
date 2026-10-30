# Reproduction

Use one worker and numerical thread. Historical inputs are read only from the completed lane 1 and lane 7 clones at the absolute paths in the scripts. The 582 `INPUTS.json` closure is pinned in `AUTHENTICATION.json`; lane 7's copy of the same 65 files was also checked. The archived fixture and toy files come from completed 597, not any newer task. `generated/` is ignored; preserve existing generated outputs before starting in an empty checkout. The node source adapter enforces its own forbidden-input checks. No Eye data is needed.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export EDIT_NAMESPACE=629000000 NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane7
D=results/qt_corner_precision_forward_20261030
mkdir -p "$D/generated"
/Users/vycdev/eyeloop/venv/bin/python "$D/stat_controls629.py"
node --single-threaded --v8-pool-size=1 "$D/physical_controls629.cjs" "$D/generated/physical_controls.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/controls629.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/study629.py" jobs pilot
node --single-threaded --v8-pool-size=1 "$D/generate629.cjs" "$D/generated/pilot/jobs.json" "$D/generated/pilot/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/study629.py" scan pilot
/Users/vycdev/eyeloop/venv/bin/python "$D/study629.py" jobs main
node --single-threaded --v8-pool-size=1 "$D/generate629.cjs" "$D/generated/main/jobs.json" "$D/generated/main/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/study629.py" scan main
```

The validation jobs are the first four English and first four Finnish IDs of the main jobs, interleaved, with stage `main`. Write these to `generated/validation/jobs.json`, create that directory, then run:

```sh
node --single-threaded --v8-pool-size=1 "$D/generate629.cjs" "$D/generated/validation/jobs.json" "$D/generated/validation/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/verify629.py"
cp "$D/generated/main/tables/summary.json" "$D/MAIN_SUMMARY.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/report629.py"
```

The run's exact job lists and bulk files are pinned in `GENERATED_MANIFEST.json`. Rebuild paths are required to be empty. Historical generated archives are necessary for the completed-fixture replay. The corrected post-main fault-injection ordering and retained pre-fix receipts are documented in `REPORT_FIX.json` and the report; reproduction does not retroactively change that ordering.
