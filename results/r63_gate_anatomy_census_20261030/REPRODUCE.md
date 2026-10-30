# Reproduce partial pre-pilot checks

From this checkout, with the exact step-632 input paths available in lane 1:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_gate_anatomy_census_20261030/auth648.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_gate_anatomy_census_20261030/gates648.py
```

The authentication receipt includes a fresh UTC timestamp; the other receipt is deterministic. These scripts are partial controls, not an independent census. They do not use the ignored generated directory or regenerate original packets.
