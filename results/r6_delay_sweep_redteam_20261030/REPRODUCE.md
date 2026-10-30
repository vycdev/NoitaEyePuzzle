# Reproduction

Run sequentially from the repository root in a fresh checkout with an empty `results/r6_delay_sweep_redteam_20261030/generated/`. The named lane 9 step 654 generated packets and exact lane 1 632 public closure must be present at the paths in the scripts. The imported slow discovery is the shared lane 9 step 654 definition; the generator uses the authenticated 632 closure with the pinned 654 namespace. Do not replace them with unrelated results. The original research deadline was 2026-10-30 13:54:12 UTC, leaving 20 minutes of the original three-hour cap. `STEP677_DEADLINE` was added after the run solely to permit a future replay with its own clock; without it the original deadline applies. Clock and duration fields and the preserved first failed/incoherent sequence are not expected to reproduce byte for byte.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export STEP677_DEADLINE="$(/Users/vycdev/eyeloop/venv/bin/python -c 'import datetime; print((datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=9600)).isoformat())')"
export TASK677="$PWD/results/r6_delay_sweep_redteam_20261030"
mkdir -p "$TASK677/generated"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/audit.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/mechanics.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/manifest_auth.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/setup.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/rehearse.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/mutation_check.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/pilot_full.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/regen.py" pilot
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/pilot_instrument.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/forecast.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/select_coverage.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/main_audit.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/regen.py" main
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/post_audit.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/build_report.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK677/consumer2.py"
```

Proceed to main only if the rehearsal, actual mutation controls, pilot, pilot replay, sensitivity and doubled runtime forecast pass. The JSON comparison is canonical; the Markdown comparison is bytewise. Rebuild the SHA-256/size inventory after outputs are present with `/Users/vycdev/eyeloop/venv/bin/python "$TASK677/manifest.py"`. The file list differs when replaying without the first-sequence preserved diagnostics. Historical step 654 and its earlier supplemental sequencing limitation remain unchanged.
