# Reproduction

Use Python 3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, with `python-sat` and OR-Tools installed. The six exact input files must exist at the lane-2 paths in `INPUT_PINS.json`, with their listed hashes. The notes, protocol and source semantics are pinned there as well. Commands below run from the repository root; all generated files stay in this task's ignored directory. Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1` for each command.

```sh
/Users/vycdev/eyeloop/venv/bin/python results/stalled_wrong_class_existence_20261029/controls235.py
/Users/vycdev/eyeloop/venv/bin/python results/stalled_wrong_class_existence_20261029/sat_controls235.py
/Users/vycdev/eyeloop/venv/bin/python results/stalled_wrong_class_existence_20261029/mechanical235.py
/Users/vycdev/eyeloop/venv/bin/python results/stalled_wrong_class_existence_20261029/census235.py
```

The last command reruns the entire bounded experiment, replacing generated files and receipts; timeout timing and solver traces need not reproduce byte-for-byte. A single case's deterministic model/domain export is produced by `worker235.py CASE_ID`; this also starts its solver, so run under the frozen 600-second process limit. To check an existing UNSAT receipt, `verify235.py CASE_ID` reconstructs the exact CNF and independently checks its proof; the recorded 60-second checker limit must be applied externally. No timeout constitutes a proof. Hashes and sizes of the actual generated files are in `GENERATED_MANIFEST.json`.

To reproduce the supplemental independent proof check (using the saved actual proof and formula), compile and test the checker first, then reconstruct and compare the formula before verification:

```sh
clang++ -O2 -std=c++17 results/stalled_wrong_class_existence_20261029/rup235.cpp -o results/stalled_wrong_class_existence_20261029/generated/rup235
/Users/vycdev/eyeloop/venv/bin/python results/stalled_wrong_class_existence_20261029/rup_controls235.py
/Users/vycdev/eyeloop/venv/bin/python results/stalled_wrong_class_existence_20261029/supplemental_verify235.py
/Users/vycdev/eyeloop/venv/bin/python results/stalled_wrong_class_existence_20261029/audit235.py
```

The original Python proof checker timed out and its original census status remains preserved. The C++ checker was developed after that result and is separately documented; its verification keeps the original 60-second checking limit. Deletion steps are ignored conservatively; every accepted added clause is checked by reverse unit propagation. It does not support RAT steps and rejects any addition it cannot verify as RUP.
