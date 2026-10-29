# Reproduce step158

Python3.12 with NumPy/SciPy, one numerical worker/thread. No packages were installed and no external data was downloaded. The pinned input allowlist is in PROVENANCE.json. Only published scalar counts and saved synthetic step122/121 receipts are used; no Eye arrays or step156/Q4 outputs are permitted.

Do not overwrite the original receipt set. From the repository root, set a fresh ignored output location and start time for a newly authorized reproduction:

```sh
export LPI158_OUTPUT_DIR="$PWD/results/lag_profile_inverse_design_20261029/generated/replay"
export LPI158_START_UTC="$(date -u +%Y-%m-%dT%H:%M:%S+00:00)"
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

Run these sequentially with `/Users/vycdev/eyeloop/venv/bin/python` (the unqualified `python` command was absent in the executor shell):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/lag_profile_inverse_design_20261029/reproduce122.py
/Users/vycdev/eyeloop/venv/bin/python results/lag_profile_inverse_design_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/lag_profile_inverse_design_20261029/search.py
/Users/vycdev/eyeloop/venv/bin/python results/lag_profile_inverse_design_20261029/audit.py
/Users/vycdev/eyeloop/venv/bin/python results/lag_profile_inverse_design_20261029/certificate.py
```

The freeze refuses to overwrite an existing FROZEN.json. `common.py` creates task-local tmp/cache directories and enforces the original3.5-hour cap from the chosen start. The source-state/recovery limitations remain binding; do not generate a pilot or screen after the failed control. Seed namespace158,000,000 is reserved; these calculations contain no random draws.

The two fixed-key checks reproduce FORMULA_VALIDATION expectations exactly; ANALYTIC.json itself has no fixed-key cells, so its complete analytic.main output is reproduced separately. If ignored step122 generated/KEYS.json is unavailable in a different clone, regenerate only the historical synthetic keys with the published step122 key seeds in an ignored local output, authenticate against its saved manifest, or report the reproduction blocked. Do not alter or replace historical receipts.

The interval certificate evaluates exact Fraction powers at the literal frozen float nodes, then rounds every bound outward. It removes one tiny-negative-diagonal boundary admitted by the exploratory tolerance, certifying37,280,700 legal combinations versus37,282,501 in the larger numerical search. Both sets are empty. Its scope is the finite grid with all r continuous; it supplies no certificate between grid nodes or for the historical source/key prior.

`fold.py` and `finalize.py` are closeout bookkeeping, not research reproduction commands. **Do not rerun the fold as an experiment**: it intentionally deletes imported pending handoffs, and Git plus LEDGER_FOLD/FOLD_INTEGRITY preserve their original content and hashes. `finalize.py` builds/tests the map and authenticates the original fold. Subsequent archive regenerations should run their own map/artifact checks without mutating these historical outputs.
