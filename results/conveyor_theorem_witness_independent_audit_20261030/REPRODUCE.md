# Development reproduction only

From repository root, one thread:

```sh
mkdir -p results/conveyor_theorem_witness_independent_audit_20261030/generated
clang++ -O3 -std=c++17 results/conveyor_theorem_witness_independent_audit_20261030/census543.cpp -o results/conveyor_theorem_witness_independent_audit_20261030/generated/census543
results/conveyor_theorem_witness_independent_audit_20261030/generated/census543 6 > results/conveyor_theorem_witness_independent_audit_20261030/generated/pilot6.txt
results/conveyor_theorem_witness_independent_audit_20261030/generated/census543 8 10 > results/conveyor_theorem_witness_independent_audit_20261030/generated/pilot8.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/conveyor_theorem_witness_independent_audit_20261030/controls543.py > results/conveyor_theorem_witness_independent_audit_20261030/generated/development_controls.json
/Users/vycdev/eyeloop/venv/bin/python results/conveyor_theorem_witness_independent_audit_20261030/symmetry_control543.py > results/conveyor_theorem_witness_independent_audit_20261030/generated/symmetry_control.json
```

The pilot output embeds elapsed time and is therefore not byte reproducible. No freeze or empty-tree comparison was performed. Do not treat these development commands as the requested complete or certified census.
