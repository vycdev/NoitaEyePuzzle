# Step 2009 reproduction

The [freeze](FREEZE.json) pins the two native launcher files, CaDiCaL backend,
both arms' source, practice books and draw seeds. The launcher and library live
in `generated/build/` beside this receipt. Arm A calls the original step 1999
worker with seed 0. Arm B adds only the two clause families in
[`nj2009_clauses.py`](../../scripts/nj2009_clauses.py) before building the inherited
transitions. For another join using the same row convention, call
`add_no_doubles(formula, n, bank, moves, space_site)` once the bank and move
literals are defined. For a different advance, conjugate the positions and
the move to the unit-advance gauge first. [Derivation](MODEL.md)

On macOS, using the pinned venv and the recorded local inputs:

```sh
~/eyeloop/venv/bin/python -B scripts/nj2009_intake.py
~/eyeloop/venv/bin/python -B scripts/nj2009_oracle.py
~/eyeloop/venv/bin/python -B scripts/nj2009_run.py freeze
# The original run committed and pushed the freeze here.
~/eyeloop/venv/bin/python -B scripts/nj2009_run.py pilot
~/eyeloop/venv/bin/python -B scripts/nj2009_run.py dev
~/eyeloop/venv/bin/python -B scripts/nj2009_run.py fresh
```

These are the original stage commands, with the recorded `START.json`.
The two later solver commands require the previous gate to pass. Use empty
task-local generated run directories to repeat a stage and a fresh awake
clock for a new run. The archived baseline inputs come from the two
exactly named result bundles in the freeze. The archived answers are read
from the lane 1 clone only after the pilot outputs are sealed.
The tracked packets contain synthetic glyphs and anonymous crib patterns.
Post-seal evaluator copies and solver witnesses stay in task-local ignored
storage. Native cutoff accounting and search times can vary on replay.
