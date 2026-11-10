# Reproduce AFFINEREP1282

Use Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, with numpy/scipy/ortools and clang++. Run from this clone. Do not execute historical setup/run scripts or read private fixtures.

The scientific definitions are in the task-owned af1282 scripts. All original inputs are pinned by PINS.json; the frozen1279 wrapper checks every inherited code/geometry hash. Sources are regenerable from SOURCES.json URLs, with exact body hashes required; all raw/body captures stay under generated/af1282/books. New source selection is dynamic and will choose different works as reservations grow.

For a new independent reproduction, copy the scripts to a new task prefix and change the UTC start before running; the original hard clocks intentionally cannot be restarted. Preserve the scientific settings and input hashes. Sequence:

1. af1282_stage0.py
2. af1282_stage1.py and af1282_decide.py
3. af1282_sources.py; enforce the frozen normalized body-length check
4. af1282_pilot.py freeze, then af1282_pilot.py main
5. af1282_refine.py validates equivalent row merging; af1282_equivalent_run.py pilot applies it uniformly within each original35s total ceiling, preserving primary outputs. This may run alongside main, with at most two single-thread workers.
6. af1282_equivalent_run.py eye freezes the final structural test, runs both branches separately, and never decodes text.
7. af1282_replay.py and af1282_finish.py; stage only task-owned artifacts and run scripts/check_artifact_budget.py.

The supplemental af1282_searchcheck.py replays the20 original correctness plants, extending only previously capped unknown-naming searches to40s. It is not a fresh cohort or a recovery gate. All task child sessions must finish before closeout. Exact maxima require lower=upper; capped intervals must remain intervals. No long-job continuation is requested.
