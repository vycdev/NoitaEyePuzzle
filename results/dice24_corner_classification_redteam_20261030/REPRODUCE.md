# Reproduction and chronology

Inputs are explicitly enumerated and authenticated by the archived step-634 ALLOWLIST.json, including the step-616 saved packet whose path, size and SHA-256 are in AUTHENTICATION.json. The copies of the frozen 634 generator and its local dependencies here are identical to the authenticated sources; sharing them verifies seed replay, not source-law independence. Independent measurement and literal oracle are rebuild656.py and oracle656.py; the 616 canonical discovery is also used as a shared check. Python 3.12.15 from `/Users/vycdev/eyeloop/venv/bin/python`, Node v24.21.0, standard-library reducers; numerical thread settings are fixed to one in the entrypoint. Resampling seed 65620261030, 2,000 whole-block language-stratified replicates; source/key/null seeds derive from the pinned worker and saved trial IDs.

The first pilot failed the frozen generator's path guard; ATTEMPT1_FAILURE.json and generated/pilot_regeneration/worker.log preserve it. The generator files were copied unchanged into this owned task directory. The next pilot was interrupted after literal discovery was found missing from the forecast; partial output is preserved. A subsequent exposed recount ran but its actual entrypoint lacked injected control-failure and budget-stop tests; the earlier CONTROLS.json and VALIDATION.json record the resulting INCOMPLETE verdict, and previous receipts are also in generated/attempts. The owner directed continuation within the same original time cap. The missing actual-entrypoint and 128-block writer controls were added; all continuation controls preceded its pilot. The resulting controlled continuation agrees on the specified comparisons, with chronology and exposed data explicitly retained. It is not a fresh prospective replication.

Executed continuation commands:

```
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_corner_classification_redteam_20261030/runner656.py
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_corner_classification_redteam_20261030/consumer_cont656.py
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_corner_classification_redteam_20261030/compare634_656.py
```

The original hard deadline is deliberately fixed in rebuild656.py. To reproduce later, use a fresh owned generated directory and update START to the new UTC start epoch; preserve historical receipts. Regeneration creates exclusive directories and requires the original public corpus closure. GENERATED_MANIFEST.json records all retained bulk artifacts, including interrupted outputs; rows and full tables are ignored. The 616 input hash is pinned and checked before data processing; no data from other continuing steps is used.
