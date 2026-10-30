# Reproduction

Use one worker and one numerical thread. Run from the repository root with the absolute Python interpreter. Existing ignored generated output directories must first be moved to an owned archive path; worker output files deliberately use exclusive creation. Preserve EYE_STARTED and EYE_RESIDUES and never invoke eye again for validation. The Eye is not needed to reproduce any table from saved structural rows.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/prepare650.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/run650.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/run650.py reference
```

The original one-shot `run650.py eye` operation is already sealed. It reads data/derived/messages.json once, strips each leading marker, applies both detectors, and persists only passage positions and residues. It is not part of a replay command.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/validate650.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/deliver650.py
```

The historical first control attempt and the one fixture repair are retained under generated/pre_repair; current source implements the repaired, consistent finalizer. prepare650 authenticates its exact code closure and nine books before copying. Books were available at exact copied/public paths in the main or lane3 clone and have the committed SHA pins; no download was used. NumPy/SciPy are available in the owner venv; only SciPy's beta quantiles are used for arithmetic finalizer fixtures. Node encoders use builtins. Task seed namespace650000000; physical650000100, fresh phase reference650100000. There is no pilot or main seed output. Bulk files are ignored and pinned in GENERATED_MANIFEST.
