# Reproduction and scope

Do not execute `run.py` as a program: its automatic main branch does not encode the discovered procedural stop. Its hash is frozen in PROTOCOL.json; its scoring and finalization functions are used by validate.py. To independently replay the pilot, first remove or rename only this task's ignored `generated/rebuild` destination, then run:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/return_removal_effective_deletion_20261030/validate.py
```

This reads only the two exact named lane2 files and manifests, step108's cohort list/provenance, the frozen code and this task's pilot receipt. It authenticates source hashes and order, regenerates all masks and interventions, checks independent endpoints and pair-loop scores, and compares the complete table and inference to PILOT.json. It writes an ignored rebuild and a compact REBUILD.json. It does not run the reserved slice. Bulk files and SHA-256 sizes are in GENERATED_MANIFEST.json; the source packet paths and historical hashes are in AUTH.json.

The later fixture-only rehearsal is `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/return_removal_effective_deletion_20261030/preseal_rehearsal.py`; it requires its ignored `generated/preseal_fixture` destination not to exist. The retrospective mask-only audit is `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/return_removal_effective_deletion_20261030/audit_pilot_masks.py`. Neither command scores the reserved slice; the latter does not score the pilot. Their masks are sealed after the original pilot and do not satisfy the prior-seal requirement.
