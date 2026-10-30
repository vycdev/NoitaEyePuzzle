# Reproduce step 675

The saved input is the exact lane-5 step-653 generated closure listed in its committed `GENERATED_MANIFEST.json`. It was checked in full by size and SHA-256; step 653's `AUTHENTICATION.json` and `BOOK_NORMALIZATION.json` record the earlier public-source pins and book normalization. The main packet archive and books are read only from that named lane-5 path. Do not substitute another archive silently. All generated outputs go under this directory's ignored `generated/`; `GENERATED_MANIFEST.json` gives their exact sizes and SHA-256, including the preserved failed pilot jobs and local Python cache. The factory is copied from those manifest-named files; `factory_generate.cjs` is the step-653 orchestration wrapper and shares only its authenticated source/key factory and canonical passage finder. The separate scientific counters, graph/floor reducers, direct physical replay, bootstrap and both report consumers are task-owned Python implementations. No producer scientific counter or report module is imported.

The following commands reproduce the successful pipeline from a fresh checkout with this task's `generated/` absent. Record a new UTC start and replace the historical `START` constant in an owned copy of `runner.py` for a replay after the original deadline; do not call such a replay a fresh experiment. Set the environment for one numerical thread and repository-local temporary storage. `setup` copies only entries explicitly named `generated/factory/` in the step-653 manifest. Each `pilot_regen` and `main_regen` destination must initially be absent.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export TMPDIR="$PWD/results/k0_near_full_dose_redteam_20261030/generated" XDG_CACHE_HOME="$PWD/results/k0_near_full_dose_redteam_20261030/generated"
mkdir -p "$TMPDIR"
/Users/vycdev/eyeloop/venv/bin/python results/k0_near_full_dose_redteam_20261030/runner.py setup
/Users/vycdev/eyeloop/venv/bin/python results/k0_near_full_dose_redteam_20261030/controls.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_near_full_dose_redteam_20261030/runner.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/k0_near_full_dose_redteam_20261030/runner.py main
/Users/vycdev/eyeloop/venv/bin/python results/k0_near_full_dose_redteam_20261030/runner.py regen
/Users/vycdev/eyeloop/venv/bin/python results/k0_near_full_dose_redteam_20261030/rebuild.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_near_full_dose_redteam_20261030/additional_checks.py
```

`PILOT.json` contains the release forecast; `CLOCK.jsonl` records the historical start and stage boundaries. `CONTROLS.json` captures pre-release fixtures. `MAIN_AUDIT.json`, `REGENERATION.json`, `REBUILD.json` and `ADDITIONAL_CHECKS.json` capture distinct validation scopes; `ROWS.json`, `TABLES.json` and `REPORT.md` are the independently rebuilt outputs. All numerical/ID comparisons to step 653 passed. The independent report is intentionally shorter than 653 Markdown; its own second consumer reproduces its contents exactly. The step-653 graph's closure cap and this reconstruction both use 70; JSON whitespace/key order and the added book subgroup are serialization/scope differences only.

The first fixture had an incorrect prewritten exposure of 5 instead of 3; it was corrected once and rerun. The first pilot failed at seed replay because the wrapper's relative path was wrong; the failed job list is preserved as `generated/pilot_regen_failed_path/jobs.json`, the wrapper was moved to the correct level, and the complete pilot was rerun. The coherent report fixture was strengthened before main release to ensure its numerical graph values match its hit flags. The later additional checks do not change the original classifications or release gate. Fixed books, manufactured openings, shared generator and exposed history limit interpretation.
