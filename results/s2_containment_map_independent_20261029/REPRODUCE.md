# Reproduction

Requires the pinned, read-only 229, 234 and 254 inputs at the absolute paths in AUTH.json and Python 3.12 with NumPy and SciPy. The script uses one worker and sets numerical thread pools to one. Run from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/rebuild265.py auth
/Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/rebuild265.py controls
/Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/rebuild265.py rehearsal
/Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/rebuild265.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/rebuild265.py production
/Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/rebuild265.py compare
```

These commands overwrite owned receipts and generated files. Freeze records the script hash, protocol and prior exposure; production verifies the hash, closes and seals its outputs before comparison. Hash and size of generated artifacts from this run are in GENERATED_MANIFEST.json. Historical execution-time/replay/regeneration metadata are not independently reproduced. The fixed runtime forecast refers to the original run's UTC start and must be adapted for a later replay.

The supplemental audit was frozen after the original numbers and one development packet were exposed. Within the original deadline, its additional commands were:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/supplement265.py preflight
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/supplement265.py freeze
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/supplement265.py execute
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/supplement265.py compare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/s2_containment_map_independent_20261029/normalization265.py
```

The supplemental script enforces the original 2026-10-29 22:12:41 UTC deadline and 25-minute production reserve. Repeating it after that time requires a new task-local copy with a new deadline and a new seal; its source/key dependencies remain pinned, shared factories rather than independently regenerated source libraries. The separate normalization diagnostic can be run directly without the deadline guard.
