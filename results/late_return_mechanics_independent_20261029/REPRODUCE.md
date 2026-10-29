# Reproduction

Run from repository root. Python 3.12; clang++ C++17; no numerical package needed. Keep `PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`. Inputs must be copied from the two exact lane8 step234V2 paths and match the two pins in `pipeline.py`; the copied producer manifest matches them. No source regeneration or other bulk inputs are used.

```
clang++ -O3 -std=c++17 results/late_return_mechanics_independent_20261029/finite.cpp -o results/late_return_mechanics_independent_20261029/generated/finite
/Users/vycdev/eyeloop/venv/bin/python results/late_return_mechanics_independent_20261029/fixtures.py
/Users/vycdev/eyeloop/venv/bin/python results/late_return_mechanics_independent_20261029/pilot.py
sh results/late_return_mechanics_independent_20261029/rebuild.sh
```

The rebuild writes its fresh destination under `generated/rebuild/`; it runs finite N4/5/6, prediction, independent physical evaluator, post-seal predecessor reconciliation, and supplementary onset audit, then compares their deterministic files. It assumes the original sealed outputs exist for comparison. Onset through lag64 was an explicitly retained wrong diagnostic, not a replacement for the frozen lag1–64 occupancy table. Clock and pilot runtime fields are excluded from deterministic comparisons. `GENERATED_MANIFEST.json` records bulk sizes/hashes; byte comparisons are the scientific determinism check.
