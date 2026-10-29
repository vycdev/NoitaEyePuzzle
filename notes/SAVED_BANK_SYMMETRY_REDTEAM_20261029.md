# Saved-bank symmetry red team, step 232 — incomplete

No Eye text was sought or appeared. This is an exposed synthetic-only partial replay, **not a completed independent census**. Start: 2026-10-29 17:54:27 UTC. The Mac was specified never to sleep. One Node worker ran at a time, with numerical pools set to one; the physical replay completed before the preliminary tests.

## Stop and reason

The spec-first requirement was not met. Before inspecting the original public codecs I wrote and hashed [first_spec.py](../results/saved_bank_symmetry_redteam_20261029/first_spec.py), but that file contains generic bank/codec primitives and provisional state updates; it does not implement CH8's chart or CH9's two-letter shift and does not correctly fix all producer transition details. For example, its S02 `step_s02` maintains a direction variable, whereas the exposed producer applies a negative increment only on the space event. After the producer definitions were viewed, the missing pre-inspection implementation could no longer be supplied retroactively. The requested ordering is a precondition to the full census; it is not valid to claim it was met by later code. The required preparation, pilot, production finalizer, frozen run prediction and post-seal comparison therefore remain incomplete. No prediction output or replacement seal was made, and no step 216 generated prediction or validation table was opened. This is an execution failure, not missing data or a negative result.

The inspection printed both whole permitted producer files, including unrelated functions; this exceeded the instruction to inspect only the precise key and encoder functions, although no study/evaluator entry point was executed. The physical replay imports the public modules to call their pure deterministic key factories. Their import closure is broader than those functions: all 44 paths listed in step 216's `CODE_CLOSURE.json` were checked against its pins and matched. This shared dependency and informed implementation prevent a claim of fully independent code provenance.

## Completed checks

The three packet files matched the sizes and SHA-256 pins in step 216's `INPUTS.json`. The exact 224 selected identities were found once each: 64 S01, 64 S02, 64 CH8 and 32 CH9, preserving the 32/32 EN/FI split in each main cohort and 16/16 in CH9 pilot. For every selected packet, [replay.cjs](../results/saved_bank_symmetry_redteam_20261029/replay.cjs) regenerated the synthetic key, checked its digest, decoded saved ciphertext, verified the source digest, and re-encoded every body exactly: **224 packets, 2,016 bodies and 230,048 characters**. Per-packet hashes and counts are in [PHYSICAL_PARTIAL.json](../results/saved_bank_symmetry_redteam_20261029/PHYSICAL_PARTIAL.json). The encoding and decoding directions share one state implementation; this is not the requested separately structured state and bank audit.

A short synthetic word under each law, fixture namespace 232000001, matched the original public encoder and round-tripped through the new code. Record equality rejected changes to the recorded previous face, phase, queue, raw-bank entry and emitted face; this is only an equality check, not the required semantic mutation validator, and the chosen mutation is not demonstrated to be consumed by every law. [PHYSICAL_TESTS_PARTIAL.json](../results/saved_bank_symmetry_redteam_20261029/PHYSICAL_TESTS_PARTIAL.json) records its limited scope. Preliminary selector/equality-kernel tests cover empty selection, an exact 24-character run, cut clipping, forward and reverse collisions, puncturing and an omission discrepancy. They do not cover all required boundary, law-specific and finalizer cases. The preliminary selector and kernel checks are not a pilot, and no selected saved-bank run was analyzed.

The first-code SHA-256 was `43efbc67698dbde5f3b71a2fb805b9611289231af70bda72b0589e790633ebc6`, recorded at 17:54:49 UTC before producer inspection. The checkpoint after physical replay was 17:55:39 UTC; preliminary checks finished by 17:56:14 UTC. [HASHES.json](../results/saved_bank_symmetry_redteam_20261029/HASHES.json) pins the task-owned files and specifies the read allowlist and input pins. Commands, from repository root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 node results/saved_bank_symmetry_redteam_20261029/replay.cjs
python3 results/saved_bank_symmetry_redteam_20261029/preparation.py
node results/saved_bank_symmetry_redteam_20261029/physical_tests.cjs
```

No count of selected runs or bank comparisons, matched or disputed step 216 fields, new symmetry finding, convergence claim, cipher exclusion, key bits or recovery-gate credit is claimed. Overlapping runs would be dependent and missing finite suffixes censored. No Eye data, private fixture, historical answer, game, external post, install, other-process intervention, or system setting was accessed. The failed earlier seal was not touched.
