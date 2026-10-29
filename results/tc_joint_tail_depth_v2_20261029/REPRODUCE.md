# Step206 reproduction

Use Python3.12 with NumPy/SciPy in the existing owner venv. No download or install.
Run from repository root, serially with one computation at a time. All scripts
set numerical worker pools1 before imports. `python` is absent from this shell's
PATH, so use `/Users/vycdev/eyeloop/venv/bin/python`. macOS sandbox rejected the
attempted nice10 reduction; this is recorded, not treated as a blocker.

1. `.../python results/tc_joint_tail_depth_v2_20261029/prepare.py`
   authenticates cached Step200 synthetic vectors, Step172 canonical rows and
   producer protocols; recomputes766-case selection and arithmetic floor.
2. Before any pilot score, register PROTOCOL.md SHA256 plus UTC and code/input
   pins as PILOT_REGISTRATION.json. The original registration is committed.
   The recorded protocol SHA and source code must match before running the pilot.
3. `.../python results/tc_joint_tail_depth_v2_20261029/pilot.py`
4. `.../python results/tc_joint_tail_depth_v2_20261029/independent.py`
5. `.../python results/tc_joint_tail_depth_v2_20261029/validate.py`
6. `.../python results/tc_joint_tail_depth_v2_20261029/closeout.py`

Here `.../python` means `/Users/vycdev/eyeloop/venv/bin/python` in every command.
The original hard-cap clock is intentionally immutable; replaying after its
three-hour deadline will refuse to run. For a later authorized reproduction,
copy these task-owned scripts to a new task directory, record the new start,
and preserve the original frozen protocol/registration/code/results untouched.
Do not claim that new execution is the original registered run.

All stochastic operations are PCG64 selections of **saved** rows under seeds
206000001..206000005. There are no key, source or cipher draws. All row identities,
selection indices, p values and integer T counts are in CAPABILITY.json; pilot
numeric matrices are ignored generated/pilot_arrays.npz. The cached full vectors
are ignored generated/vectors.jsonl, authenticated against Step200's committed
manifest. Step200 used authenticated original synthetic packets and canonical
Step172 RESCORED.jsonl; its input hashes are retained in INPUTS.json. The full
766-row binding reference was selected but never scored or LOO-calibrated.

The primary capability fails(b,c). No binding seal or Eye computation is valid
under this protocol. FREEZE.json is an ineligibility/archive receipt, not an
authorization. EYE_RESULT/DIRECTION/INDEPENDENT carry explicit target nulls.
All four generated finalizer fixtures are routing/serialization checks; three
inject a numerator into a saved-pseudo-query score. They are not genuine
misfit/inconclusive/compatible scorer results or Eye evaluations.

No shared script, ledger, map, README or AGENTS edits. No map build. Delivery:
syntax via compile() without bytecode, local report-link existence, staged
`git diff --cached --check`, then
`/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py`.
