# Reproduction

Inputs are the exact paths and hashes in INPUT_PINS.json, including the stored packets and scores in the read-only lane 1 checkout. The frozen code hash is in FREEZE.json. Generated outputs are ignored; use a fresh owned generated directory and run from the repository root, serially, with the named Python:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_late_source_pilot_independent_recount_20261030/recount.py pre
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_late_source_pilot_independent_recount_20261030/recount.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_late_source_pilot_independent_recount_20261030/recount.py full
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_late_source_pilot_independent_recount_20261030/recount.py compare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_late_source_pilot_independent_recount_20261030/recount.py rebuild
```

The original frozen clock enforces the historical deadline and must be adapted for a future replay; adapting it creates a new code hash and is not a reproduction of the original seal. The code does not produce new sources, keys, nulls or ciphertexts. Controls/fixture routes lack the required pre-pilot instrument-to-final-report integration, so the comparison MATCH is not an overall protocol MATCH.
