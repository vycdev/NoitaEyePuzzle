# Step 481 recount

The original stage packets, scores and jobs in the lane-2 archive must match INPUT_CLOSURE.json. The SHA-256 code and inputs in FREEZE_481.json are checked by the runner. The frozen comparator inventories producer tables only after verifying SEAL_481.json; postseal_audit481.py is a supplementary semantic comparator and power bootstrap written after sealing and inspecting producer structures. It was not part of the pre-pilot freeze. See the note for the pre-pilot control-order limitation.

Run serially from the repository root, with this environment for each Python command:

```sh
export TMPDIR="$PWD/results/key_source_grid_independent_recount_20261030/generated"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/controls481.py
/Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/recount481.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/recount481.py full
/Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/render481.py
/Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/compare481.py
/Users/vycdev/eyeloop/venv/bin/python results/key_source_grid_independent_recount_20261030/postseal_audit481.py
```

The full runner overwrites generated/measurements.json. Compare its SHA-256 against SEAL_481.json; move it aside and repeat the full runner for an empty-output rebuild. Renderer output should match NUMERICAL_RECOUNT.md. Pilot and process timings vary. Measurements include synthetic ciphertext S and H only, not plaintext or keys. No original experiment is rerun.
