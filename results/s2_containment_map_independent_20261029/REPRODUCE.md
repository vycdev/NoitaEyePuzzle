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
