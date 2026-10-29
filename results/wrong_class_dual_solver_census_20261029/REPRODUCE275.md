# Reproduction

Run from the repository root with Python 3.12.15, OR-Tools 9.15.6755, python-sat 1.9.dev17 (CaDiCaL 195), and clang++ available. The exact lane-2 synthetic paths and hashes are in `INPUT_PINS.json`. Each command uses one numerical worker. The commands below overwrite this task's ignored generated outputs and some receipts; preserve a copy of those outputs before rerunning. `barriers275.py` and `production_cp_controls275.py` reject pre-existing raw outputs instead of silently overwriting them; move the corresponding prior raw files to a separate ignored subdirectory first. The old freeze and initial exploratory output must remain preserved.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/wrong_class_dual_solver_census_20261029/generated"
P=/Users/vycdev/eyeloop/venv/bin/python
D=results/wrong_class_dual_solver_census_20261029
"$P" "$D/controls235.py"
"$P" "$D/sat_controls235.py"
"$P" "$D/mechanical235.py"
"$P" "$D/tiny275.py"
"$P" "$D/symmetry275.py"
clang++ -O2 -std=c++17 "$D/rup235.cpp" -o "$D/generated/rup235"
"$P" "$D/rup_controls235.py"
"$P" "$D/pilot275.py" 223000002 sat
"$D/generated/rup235" "$D/generated/pilot_223000002.cnf" "$D/generated/pilot_223000002.proof"
"$P" "$D/barriers275.py"
"$P" "$D/route_controls275.py"
"$P" "$D/process_controls275.py"
"$P" "$D/known_pilot275.py"
"$P" "$D/cp_retry275.py"
"$P" "$D/cp_branch_pilot275.py"
"$P" "$D/cp_fixed_pilot275.py"
"$P" "$D/production_cp_controls275.py"
"$P" "$D/main275.py"
"$P" "$D/audit_final275.py"
```

The pilot CNF and proof used in the explicit checker command are produced by `pilot275.py 223000002 sat`; the `barriers275.py` zero control instead writes `generated/223000002_sat.cnf` and `.proof`, which are checked automatically by its production audit. The branch-pilot settings were development choices after previous attempts, not a fresh statistical test. Main requires all frozen gates and 9,400 seconds remaining inside the original awake cap; its date-specific deadline will intentionally reject a later rerun unless a new task sets and records a new one. Main searches overwrite the closed case table; do not rerun over the historical sealed table. Hashes and byte sizes for generated files are in `GENERATED_MANIFEST275.json`.
