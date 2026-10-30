# Reproduction

From the repository root in a fresh task-owned generated directory, with the authenticated 661/465 dependencies and lane-2 synthetic 397 fixture available:

```sh
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/prepare703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/mirror703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/controls703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/instruments703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/freeze703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/pilot703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/pilot_audit703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/main703.py generate
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/main703.py score
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/main703.py audit
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/main703.py report
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/detail_tables703.py
/Users/vycdev/eyeloop/venv/bin/python results/wf_current_corner_map_screen_20261030/posthoc_consumer_controls703.py
```

Scripts enforce the original 2026-10-30 deadline; for later replay, use an isolated copy with a newly declared clock window and preserve original receipts. The manifest records ignored files and first attempts. Timing logs vary; deterministic packets, rows, tables and bootstrap values are replayable. Original pre-main freeze: `FREEZE_MAIN_ORIGINAL.json`; the later freeze changes only the JSON-normalized replay comparison documented in `REPLAY_JSON_FIX.json`. No Eye input is needed.
