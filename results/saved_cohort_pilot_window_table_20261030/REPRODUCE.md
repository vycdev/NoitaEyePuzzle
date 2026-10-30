# Reproduction

Requires the exact read-only lane 3 and lane 6 paths and hashes recorded in INPUT_PINS.json, Python 3.12 and SciPy. All temporary output goes into a new empty directory under this task's ignored generated directory. Run one process with numerical thread pools set to one; the script enforces the latter.

```
/Users/vycdev/eyeloop/venv/bin/python results/saved_cohort_pilot_window_table_20261030/study422.py pins results/saved_cohort_pilot_window_table_20261030/generated/replay_pins.json
/Users/vycdev/eyeloop/venv/bin/python results/saved_cohort_pilot_window_table_20261030/study422.py tests results/saved_cohort_pilot_window_table_20261030/generated/replay_tests
/Users/vycdev/eyeloop/venv/bin/python results/saved_cohort_pilot_window_table_20261030/study422.py pilot results/saved_cohort_pilot_window_table_20261030/generated/replay_pilot
/Users/vycdev/eyeloop/venv/bin/python results/saved_cohort_pilot_window_table_20261030/study422.py run results/saved_cohort_pilot_window_table_20261030/generated/replay_final
```

Compare replay_pins with INPUT_PINS and the files under replay_final against GENERATED_MANIFEST.json. Draw JSONL records include each ordered index, trial ID, and multiplicity; medians are stored by row and stream. Output contains no clocks, so byte comparisons are exact. Inputs must retain their original recorded paths; no factories or producer lag scorers are called.
