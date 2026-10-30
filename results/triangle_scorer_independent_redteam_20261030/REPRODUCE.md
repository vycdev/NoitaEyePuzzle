# Reproduction and limitation

Run with Python 3 standard library, `PYTHONDONTWRITEBYTECODE=1`, numerical pools set to one, from the repository root. The code has no third-party dependencies. It reads only the exact lane15 files described in PROTOCOL; their bytes must match its manifest. The source-clone paths are read-only.

```
PYTHONDONTWRITEBYTECODE=1 python3 results/triangle_scorer_independent_redteam_20261030/controls.py
PYTHONDONTWRITEBYTECODE=1 python3 results/triangle_scorer_independent_redteam_20261030/route_controls.py
PYTHONDONTWRITEBYTECODE=1 python3 results/triangle_scorer_independent_redteam_20261030/run.py pilot results/triangle_scorer_independent_redteam_20261030/generated/reproduction
PYTHONDONTWRITEBYTECODE=1 python3 results/triangle_scorer_independent_redteam_20261030/compare.py pilot results/triangle_scorer_independent_redteam_20261030/generated/reproduction
```

Compare `input.json`, `scores.json`, `witnesses.json`, `tables.json`, `REPORT.md`, `comparison.json` and `authentication.json` to generated/pilot; elapsed-time receipts vary. This reconstruction does not repair the failed pre-pilot sequencing requirement and does not authorize main. Controls output is deterministically regenerated, but the 384 batch was checked by scorers and serialization only, not the complete comparison/report pipeline. The producer comparison helper was written after first opening a pilot structure field and initially raised `KeyError: 5` because `hits` is a dictionary. Its corrected version was sealed before the full pilot comparison. The original traceback and timing are described in the report; no scorer was changed after pilot. No producer triangle implementation was opened.
