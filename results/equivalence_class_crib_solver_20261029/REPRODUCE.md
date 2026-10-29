# Step 170 reproduction

Run from the repository root. Python is `/Users/vycdev/eyeloop/venv/bin/python`;
set `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR` to this task's ignored
`generated/tmp`. `common.py` forces all numerical thread limits to one. The
historical code and input allowlist is exactly step157 and step142 files named
in the protocol and historical module pins. No actual Eye inputs are imported.

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/equivalence_class_crib_solver_20261029/generated/tmp"
/Users/vycdev/eyeloop/venv/bin/python results/equivalence_class_crib_solver_20261029/precheck.py
/Users/vycdev/eyeloop/venv/bin/python results/equivalence_class_crib_solver_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/equivalence_class_crib_solver_20261029/experiment.py pilot
```

Follow the **binding** `YIELD_PILOT.json` branch: `next_stage=2` runs
`experiment.py calibrate`; `next_stage=3` skips that calibration. Recovery
requires its explicit authorization receipt; any other branch stops.

```sh
/Users/vycdev/eyeloop/venv/bin/python results/equivalence_class_crib_solver_20261029/experiment.py calibrate
/Users/vycdev/eyeloop/venv/bin/python results/equivalence_class_crib_solver_20261029/experiment.py recovery --n 11
```

Run `recovery --n 17` only if N11 is PASS and at least 3600 seconds remain.
Never run commands after a binding stop except independent replay, receipt
generation and Git closeout. Search runs sequential child workers; the parent
waits, and no numerical workers overlap. `worker.py` reads only one packet,
runs the byte-identical search and passively captures all extracted witnesses.
The grading call comes after all attempted outputs/catalogues are sealed.

```sh
node results/equivalence_class_crib_solver_20261029/verify.cjs
/Users/vycdev/eyeloop/venv/bin/python results/equivalence_class_crib_solver_20261029/finalize.py
```

`CODE_SEAL.json` records exact NumPy/SciPy/OR-Tools/Python versions, every
loaded Python module file (including extensions and lazy CP dependencies),
task code hashes and the starting Git revision. Regeneration replays the exact
step142 anonymous source/key factory and fixed tags; no books or downloads
are needed. The original 157 objective and search bytes must remain unchanged.
The monotonic baseline is intentionally persistent for this run: do not reset
its clock to continue work beyond the 3.5-hour cap. A later reproduction needs
new owner direction and its own new result directory/clock.
