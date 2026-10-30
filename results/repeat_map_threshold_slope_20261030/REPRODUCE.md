# Step 689 reproduction

The delivered run started 2026-10-30 11:45:04 UTC and finished its repeated validation before 12:17:06 UTC. It uses one numerical worker/thread, the absolute `/Users/vycdev/eyeloop/venv/bin/python`, `PYTHONDONTWRITEBYTECODE=1`, repository-local generated storage and the original 661 source and rail-order namespaces. The time guards in the recorded scripts are anchored to the original run; a later independently authorized replay must copy them into a new owned directory and update only its operational start/deadline before running. Do not overwrite these receipts. The exact committed input paths and hashes are in INPUTS.json; 661 public source files are read from the specified lane-1 clone and copied into the owned generated factory.

From repository root in the original run, with an initially empty owned `generated/`, the stages were:

```text
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/authenticate689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/controls_full689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/prepare689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/pilot689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/census689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/validate689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/authenticate_sources689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/supplement_controls689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/pilot_supplement689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/preserve_first689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/census689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/validate689.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_threshold_slope_20261030/offset_report689.py
```

The first partial run and `CONTROLS_PARTIAL.json` are retained in the earlier commit. The first complete pass used the same event and table implementations, but an absolute 12-place JSON presentation; before the second pass the validation wrapper was changed to 10 significant digits, leaving frozen scientific consumers unchanged. The `preserve_first689.py` file records the equivalent explicit move commands used before the repeat; it was written after that move to make the operation reproducible. The first pass is under `generated/first_pass/`. The two sealed compact row files are byte-identical. Seed replay invokes `node --single-threaded --v8-pool-size=1` with the copied, authenticated 661 worker and `EDIT_NAMESPACE=661000000`; original trial and stage fields are preserved. `generated/final_report/tables.json` contains all shell IDs, joint failure patterns, intervals and two-sided tails; `rebuild.json` and both Markdown files are the separate consumer outputs. `GENERATED_MANIFEST.json` pins closed bulk files.

No raw Eye arrays, historical answer, private fixture, new book, game, network research post or recovery-gate input is used. These are descriptive exposed thresholds and do not reproduce a fresh test or the historical decision rule.
