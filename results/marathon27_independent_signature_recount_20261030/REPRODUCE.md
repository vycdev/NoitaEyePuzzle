# Reproduction

Python 3.12, one worker and numerical thread. The input paths in recount.py refer to the completed lane3 producer. They are authorized by its GENERATED_MANIFEST.json and checked before projection. They include synthetic ciphertext and saved passage maps, never source books or keys in the projection. The parser necessarily deserializes whole packet records transiently. The cited source stream itself contains plaintext and keys; no such fields are used, retained or intentionally examined by this route.

In a fresh sibling task directory, copy recount.py, audit.py and render.py and create its empty generated directory. Run, in order:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python recount.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python recount.py project
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python recount.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python audit.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python recount.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python audit.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python recount.py compare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python render.py
```

Timing fields in seals vary; measurement/comparison/prose hashes are deterministic. Pilot audit reads the producer score stream after the pilot seal, filtering to those trials; this deserializes the whole score stream before the main seal, although it compares only pilot rows. Main audit requires the producer score stream and marks the graph/floor projection shared. The completed run's actual order and its pre-pilot-control limitation are documented in the report.
