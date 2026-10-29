# Reproduce the synthetic pilot

Use a fresh checkout/output directory; the frozen writers deliberately refuse to overwrite existing receipts.
Python3.12.15, z3-solver5.3.2, Node24.21.0; no install was needed. Existing nine public source files must match the pins in the historical fingerprint protocol. No Eye data is required.

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/known_plaintext_ladder_20261029/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p results/known_plaintext_ladder_20261029/generated/{tmp,inputs,evaluator,outputs,logs}
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_run_20261029.py freeze
node --v8-pool-size=1 scripts/known_plaintext_ladder_20261029.cjs
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_run_20261029.py fixed
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_run_20261029.py unknown
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_audit_20261029.py
```

The controller verifies frozen code hashes and resumes completed per-case outputs without rerunning them. For a later replay, adjust the clock start before freezing in the fresh output directory; preserve the recorded protocol/settings and report that replay separately. The initial development controls use F.key(cycle83_cycle3_50,3,rng991) and R.key(full_xgak,3,rng992), with plaintexts [0,1,2,0] and [0,1,2,1]. Fixed-key contradiction controls replace the second plaintext by the first and alter its final ciphertext by+1 mod83; each call has20s. The extra unknown-cycle contradiction uses the same constructed packet with no fixed key and15s; its observed result is UNKNOWN.

After both pilots fail, stop. The closeout writer needs existing MODEL_CONTROLS.json, UNKNOWN_MODEL_CONTROLS.json and KEY_SPACES.json to preserve the original development receipts; those are committed. Replaying closeout edits the ledger/map and should occur only in a disposable checkout. Do not treat development controls, planted-key ambiguity certificates or supplied plaintext as unknown-key recovery.
