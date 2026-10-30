Run from repository root with Python 3.12, NumPy and SciPy. Exact named lane 3/6 carriers and 422 receipts must retain their pinned paths. The code limits numerical pools to one. Outputs must be new empty directories under this task's ignored generated directory.

```
/Users/vycdev/eyeloop/venv/bin/python results/pilot_summary_shift_power_20261030/study446.py controls results/pilot_summary_shift_power_20261030/generated/replay_controls
/Users/vycdev/eyeloop/venv/bin/python results/pilot_summary_shift_power_20261030/study446.py pilot results/pilot_summary_shift_power_20261030/generated/replay_pilot
/Users/vycdev/eyeloop/venv/bin/python results/pilot_summary_shift_power_20261030/study446.py full results/pilot_summary_shift_power_20261030/generated/replay_full
diff -qr results/pilot_summary_shift_power_20261030/generated/main results/pilot_summary_shift_power_20261030/generated/replay_full
```

FREEZE.json specifies seeds, grid and critical rule; GENERATED_MANIFEST.json gives byte sizes and SHA-256 for the original controls, pilot, full counts, exports, actual draw indices, and table. The main and empty rebuild matched byte for byte. Numerical report table is copied verbatim from main/table.md; THRESHOLDS.md is derived from main/table.json.
