# Partial audit reproduction

Run from the repository root using `/Users/vycdev/eyeloop/venv/bin/python`, with `PYTHONDONTWRITEBYTECODE=1`. The named step107 and step140 paths and their original files must be present in lanes 1 and 2. `audit_saved.py` authenticates the commitments and generated manifests, then checks the hand fixture and eight saved TB3 records. It writes AUDIT.json.

`replay107.py` copies the authenticated implementation-commitment inputs into task-local generated/runtime, seals a runtime manifest, selects 16 historical records, and invokes the original worker. This recorded attempt failed on a dynamically required file omitted from the copy. To reproduce this exact failed invocation, first move the current ignored generated directory aside within this task's ignored storage and create an empty generated directory, then run the script. It is intentionally not a successful replay and must not be treated as authorization to draw fresh cases. GENERATED_MANIFEST.json records the original failure artifacts and copy hashes. No pilot or main reproduction command exists because those stages were not run.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon11_remainder_screen_20261029/audit_saved.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon11_remainder_screen_20261029/replay107.py
```
