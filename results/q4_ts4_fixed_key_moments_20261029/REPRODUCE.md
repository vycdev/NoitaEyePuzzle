Run from repository root with Python 3.12, one process, PYTHONDONTWRITEBYTECODE=1 and numerical pools at one. The named lane-2 saved inputs must be present and match the historical manifest. No corpus or random generator is used.

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/q4_ts4_fixed_key_moments_20261029/step176.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/q4_ts4_fixed_key_moments_20261029/step176.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/q4_ts4_fixed_key_moments_20261029/step176_checks.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/q4_ts4_fixed_key_moments_20261029/step176_rehearsal.py
```
The sealed implementation writes LAWS.json and EMPIRICAL.json into the result root; move these into generated/ after replay. The selected full identities are in PILOT.json; per-row exact counts and complete 64-lag tables are in ignored generated bulk, authenticated by GENERATED_MANIFEST.json. CLOCK.txt is appended on replay, so preserve the historical receipt if exact original timing is needed. The supplementary script expects EMPIRICAL.json in the result root. No original input is overwritten.
