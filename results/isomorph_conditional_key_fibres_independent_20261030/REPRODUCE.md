# Reproduction

From the repository root, on a C++17 compiler and Python 3, with one worker. Commands write only this task's generated directory and receipts. Controls and the rehearsal are development-stage operations; the main freeze commits to the source hashes and length-eight protocol in FREEZE.json. The first exploratory pilot was followed by repairs, and the listed final pilot and all checks were rerun.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
clang++ -O3 -std=c++17 results/isomorph_conditional_key_fibres_independent_20261030/counter.cpp -o results/isomorph_conditional_key_fibres_independent_20261030/generated/counter
python3 results/isomorph_conditional_key_fibres_independent_20261030/experiment.py controls
python3 results/isomorph_conditional_key_fibres_independent_20261030/report.py integrity
python3 results/isomorph_conditional_key_fibres_independent_20261030/experiment.py pilot 8 466010000
python3 results/isomorph_conditional_key_fibres_independent_20261030/experiment.py main 8
python3 results/isomorph_conditional_key_fibres_independent_20261030/experiment.py rebuild 8
python3 results/isomorph_conditional_key_fibres_independent_20261030/report.py compare
```

For the separately empty directory reconstruction, create an empty `generated/empty_rebuild/generated/`, copy the frozen `experiment.py` to `generated/empty_rebuild/`, copy the compiled counter to its `generated/counter`, and run `python3 results/isomorph_conditional_key_fibres_independent_20261030/generated/empty_rebuild/experiment.py rebuild 8`. Compare normalized outputs and numerical prose using the `normalized` and `prose` functions; elapsed timings are the only excluded fields. See COMPARISON.json. Freeze and main seals pin their original outputs; regenerated timing fields and clock entries will differ. GENERATED_MANIFEST.json records the original ignored bulk artifacts.
