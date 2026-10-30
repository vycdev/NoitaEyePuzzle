# Reproduction

Run from the repository root, one process at a time. The scientific computations are synthetic and read no Eye input. `compare.py` additionally requires the named lane 2 checkout and its manifest-authorized ignored CSV.

```sh
mkdir -p results/rising_hazard_exact_independent_enumeration_20261030/generated
clang++ -O3 -std=c++17 results/rising_hazard_exact_independent_enumeration_20261030/enumerate.cpp -o results/rising_hazard_exact_independent_enumeration_20261030/generated/enumerate
/Users/vycdev/eyeloop/venv/bin/python results/rising_hazard_exact_independent_enumeration_20261030/audit.py fixtures
results/rising_hazard_exact_independent_enumeration_20261030/generated/enumerate pilot > results/rising_hazard_exact_independent_enumeration_20261030/generated/pilot.csv
/Users/vycdev/eyeloop/venv/bin/python results/rising_hazard_exact_independent_enumeration_20261030/audit.py pilot
results/rising_hazard_exact_independent_enumeration_20261030/generated/enumerate > results/rising_hazard_exact_independent_enumeration_20261030/generated/exhaustive.csv
/Users/vycdev/eyeloop/venv/bin/python results/rising_hazard_exact_independent_enumeration_20261030/audit.py summary
/Users/vycdev/eyeloop/venv/bin/python results/rising_hazard_exact_independent_enumeration_20261030/audit.py n83 > results/rising_hazard_exact_independent_enumeration_20261030/generated/n83.json
/Users/vycdev/eyeloop/venv/bin/python results/rising_hazard_exact_independent_enumeration_20261030/compare.py
```

The actual empty reconstruction regenerated the binary, exhaustive CSV, summary, prose, N83 receipt and comparison, and `cmp` matched each relevant sealed file. Fixture, pilot, and original seal are retained under generated/sealed/. See the report for the pre-pilot freeze limitation.
