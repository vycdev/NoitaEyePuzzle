# Reproduce the October 28 family-discrimination round 2

Run from the repository root with Node and the owner's Python 3.12 venv, NumPy installed. No downloads or package installation were used. Historical source functions are imported without modifying their bytes. The two public normalized corpus objects must exist at the exact paths in PROTOCOL.json; Windows-only generated inputs are not required. All experiment artifacts are task-local; the publication checkout is excluded from the generated-output manifest.

The scripts refuse to overwrite the compact protocol/results. To reproduce independently, use a separate repository checkout, supply the two public corpus objects, and begin with an absent task result directory. Preserve the original receipts. The hard clock literals record this historical run and must be given a new owner-authorized start for a later run; do not treat this document as an automatic restart authorization.

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
export UV_THREADPOOL_SIZE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export MKL_NUM_THREADS=1
node --v8-pool-size=1 scripts/family_discrimination_r2_20261028.cjs freeze
node --v8-pool-size=1 scripts/family_discrimination_r2_20261028.cjs pilot
node --v8-pool-size=1 scripts/family_discrimination_r2_20261028.cjs simulate 0
python -B scripts/family_discrimination_r2_run_20261028.py simulate
```

The launcher runs laws 1 through 8 sequentially, seals all feature/null/check files, independently replays 36 supplied-key packets and modular obstruction controls, and computes the power/self-audit receipts. It checks a persistent monotonic clock before and after every child and applies an own-child timeout within the same four-hour cap. The conservative baseline includes all earlier wall seconds before its initialization, as recorded in MONOTONIC_BASE.json. Its child output is captured in task `generated/*.log` files, without a polling loop.

Only after STAGE2_SEAL.json and POWER.json exist:

```sh
python -B scripts/family_discrimination_r2_run_20261028.py observe
```

That command reads `data/derived/messages.json` **once**, verifies the historical SHA-256, computes both predeclared feature variants in memory, writes OBSERVED.json, and applies the frozen ranking and robustness rules. It never fits a key or emits plaintext. Replaying the recorded observed feature vectors does not require reading the Eye file again.

The output-manifest receipt specifies byte sizes and SHA-256 hashes for all retained bulk feature distributions, paired nulls, sample keys/source controls and task logs. Source/corpus pins in PROTOCOL.json and the seal bind the exact sampled distributions. These are deterministic pseudorandom supplied-key simulations, with source draws shared across laws; plants, nulls, audit rows and power rows are distinct roles, not independent books or fresh Eye messages.

After writing the note and ledger/map edits, run:

```sh
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
python -B scripts/check_artifact_budget.py
```

The last command must run against the staged publication index. The original checkout rejected creation of `.git/index.lock`; publication uses the isolated checkout documented in PUBLICATION_SETUP.json, based on the already-published preceding anchor-site closeout. Copy only this task's compact files and shared-document edits, excluding generated storage; stage, check, commit and push `origin main`. If rejected, pull with rebase and push again. No research data or messages are posted elsewhere.
