# Reproduction and chronology

Inputs are explicitly enumerated and authenticated by the archived step-634 ALLOWLIST.json, including the step-616 saved packet whose path, size and SHA-256 are in AUTHENTICATION.json. The copies of the frozen 634 generator and its local dependencies here are identical to the authenticated sources; sharing them verifies seed replay, not source-law independence. The independent measurement and literal oracle are rebuild656.py and oracle656.py; the 616 canonical discovery is also used as a shared check. Python 3.12.15 from `/Users/vycdev/eyeloop/venv/bin/python`, Node v24.21.0, standard-library reducers; numerical thread settings are fixed to one in the entrypoint. Resampling seed 65620261030, 2,000 whole-block language-stratified replicates; source/key/null seeds derive from the pinned worker and saved trial IDs.

The initial pilot failed the frozen generator's path guard; ATTEMPT1_FAILURE.json and generated/pilot_regeneration/worker.log preserve that failure. The generator files were copied unchanged into this owned task directory. The next pilot was interrupted during regeneration after the executor identified that literal discovery was absent from the forecast; its partial output is preserved. The final pilot included discovery and seed regeneration. A control coverage gap remained: runner_preflight is exercised directly but the actual main entrypoint cannot receive injected control failure or budget stop. The gap was discovered after the census. Controls are therefore INCOMPLETE and the run does not earn CLASSIFICATION_REPLICATES; the repeated failure to complete pre-pilot harness coverage stops dependent work. The recorded census and validations are exposed descriptive results only.

The executed commands were:

```
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_corner_classification_redteam_20261030/rebuild656.py
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_corner_classification_redteam_20261030/consume656.py
```

The original hard deadline is deliberately fixed in the executed script. To reproduce later, use a fresh owned generated directory and update START to the new UTC start epoch; keep historical receipts intact. Regeneration creates exclusive directories and requires the original public corpus closure. Bulk manifest records the exact retained artifacts, including interrupted outputs; rows and full tables are ignored. No result should be promoted by rerunning the same exposed sample.
