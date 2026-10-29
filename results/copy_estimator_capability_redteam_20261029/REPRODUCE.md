# Reproduction

All data are synthetic. Use a fresh copy of this task directory with an empty
`generated/` directory; production opens packet files exclusively and refuses to
overwrite retained packets. Read-only dependencies are the exact paths and
hashes in INPUT_AUTH.json, including lane2's original 121 packet library and
nine pinned public books. Original step224's saved synthetic pilot is needed for
the two-group replay. Never write to another clone. No Eye inputs are needed or
permitted. Run one process at a time, Node with `--single-threaded`,
`UV_THREADPOOL_SIZE=1`, `NODE_OPTIONS=--v8-pool-size=1`; Python with
`PYTHONDONTWRITEBYTECODE=1` and numerical thread pools set to 1.

From the repository root, in order:

1. Run `node --single-threaded results/copy_estimator_capability_redteam_20261029/source_replay237.cjs` and `python results/copy_estimator_capability_redteam_20261029/audit.py replay`.
2. Run `python results/copy_estimator_capability_redteam_20261029/rehearse.py`, then `node --single-threaded results/copy_estimator_capability_redteam_20261029/producer237.cjs pilot`, `python results/copy_estimator_capability_redteam_20261029/audit.py pilot`, and `python results/copy_estimator_capability_redteam_20261029/faults.py`.
3. Authenticate FREEZE.json and its code/input hashes. Then run `node --single-threaded results/copy_estimator_capability_redteam_20261029/producer237.cjs main`, and `python results/copy_estimator_capability_redteam_20261029/audit.py main`. Seal packet and feature hashes before fitting.
4. Run `node --single-threaded results/copy_estimator_capability_redteam_20261029/producer237.cjs replay` and compare replay bytes to the first 72 main packet lines. Run `python results/copy_estimator_capability_redteam_20261029/direct_check.py`.
5. Run `python results/copy_estimator_capability_redteam_20261029/audit.py finish`, then `python results/copy_estimator_capability_redteam_20261029/verify_fit.py`. Seal the results before historical comparisons.
6. `production_rehearsal.py` exercises the actual finalizer on synthetic known ranks. In the recorded run this was done after the main result seal, a procedural limitation explicitly reported in the note; replay must not misrepresent that ordering.

The available interpreter was `/Users/vycdev/eyeloop/venv/bin/python`; Node is
on PATH. Audit outputs are deterministic except for elapsed timing in DIRECT.
The retained selection metadata contains original 224 trial IDs; the new
producer explicitly maps group g to 237000000+g, with pilot keys 237900000+g.
The packet producer is adapted from 224 and imports its historical source/model
factories; selector, BFS audit, exact PAVA and direct enumeration are new.
`GENERATED_MANIFEST.json` gives byte sizes and SHA-256 of retained ignored bulk.
