# Reproduce the Separator16 copy-window experiment

Use the macOS repository checkout, Apple Clang, Python 3.12, python-sat and
SciPy recorded in the freeze. All generated files belong under
`results/movewindow_1977_20261128/generated/`.

The intake reads the uncopied EN1 step 1965 K12 wire and frozen source
from the lane 2 spacefree archive. It reconstructs and validates the
two step 1969 copy projections, compares the detector to its frozen
17 windows per deck, and checks the supplied-move ceiling at K12.
The copied-pilot evaluator files are in the local step 1969 archive.
If they are absent, the intake reapplies the archived projection to
the authenticated synthetic pilot answers.

```sh
PYTHONDONTWRITEBYTECODE=1 ~/eyeloop/venv/bin/python -B scripts/mw1977_run.py intake
PYTHONDONTWRITEBYTECODE=1 ~/eyeloop/venv/bin/python -B scripts/mw1977_run.py build
PYTHONDONTWRITEBYTECODE=1 ~/eyeloop/venv/bin/python -B scripts/mw1977_ladder.py freeze
```

Set a new UTC and measured-awake start for a new run. Push the freeze
and verify its commit before running the ladder.

```sh
PYTHONDONTWRITEBYTECODE=1 ~/eyeloop/venv/bin/python -B scripts/mw1977_ladder.py experiment
```

The move worker takes just the move packet. The pilot evaluator compares
the returned move to the planted move in the space-zero rotation gauge.
The depth-first hand-off receives the candidate pull, an equality-pattern
opening and the full practice glyph bodies. The evaluator checks the
first complete key against the plant under one crib-consistent
renaming and replays all nine bodies independently.

The freeze records the previously committed fresh seeds, public books
and both countermodel key sources. A later run should keep the original
receipts, use a fresh ignored output location, and record new timings.
