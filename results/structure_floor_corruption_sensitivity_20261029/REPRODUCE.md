# Reproduction

Run from the repository root, with Python 3.12 and one worker; the scripts set numerical pools to one and use Node's single-threaded mode. The named lane-8 V2 packet files and manifest-resolved lane-2 definitions must still match their original pins. No other clone is written. Preserve the original output and seal files before a full rerun; work in a separate copy of this task directory. Bulk files are under its ignored `generated/` directory.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/precheck.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/controls.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/study.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/finalize.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/audit.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/certificates.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/study.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/finalize.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/certificates.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/audit.py main additional
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/regenerate.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/compare.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/check_certificates.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/report.py
```

The retained output seal was created before comparing the saved scores; `compare.py` validates that seal before reading them. The clean regeneration command independently rewrites under `generated/clean/` and compares the full scientific records and tables against the sealed run. Report generation records all generated file sizes and hashes. The certificate audit and report-writer rehearsal occurred after main, as qualified in the report.
