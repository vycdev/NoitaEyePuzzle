# Step 346 reproduction

Python 3.12: `/Users/vycdev/eyeloop/venv/bin/python`; NumPy, SciPy and Node.
No download or installation is required. Use one serial controller and one
numerical/Node thread. Task-owned temporary/cache/bulk files are under the
ignored `generated/` directory. Foreign factory/corpus paths in ACCESS.json
are exact read-only dependencies; do not write another clone.

Delivered receipts use exclusive creation and must remain immutable. Regenerate
in a new directory directly under results, copying all `.py` and `.cjs` sources.
Run `initialize_v3.py` there first: it creates fresh START/INPUT_PIN/ACCESS and
copies the unchanged foundation and closure receipts from step326, checking all
declared hashes. Step326's ignored synthetic inputs must be present at the exact
paths in INPUT_PIN; regenerate them using that run's REPRODUCE if absent. These
are synthetic packets, not historical Eye answers. Initialization records current
UTC and time.monotonic(), with cap_seconds12600. To reproduce
the delivered hash set exactly, use the original deterministic namespaces and
identical scientific code; timestamps and path-bearing receipts naturally differ.

Set PYTHONDONTWRITEBYTECODE=1 and use the absolute Python executable above.
From the repository root, replace the output prefix below for a fresh replay:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/initialize_v3.py
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/freeze_v3.py
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/stage1_v3.py
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/null_v3.py pilot
# Require237/237 accepted cells, all27 repairs,42 multinomial fits,
# and the pilot's frozen count>=120. Otherwise close; no main/Eye read.
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/launch_v3.py main_v3.py run
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/audit_solver_v3.py
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/launch_v3.py null_v3.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/launch_v3.py main_v3.py rank
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/launch_v3.py rehearsal_v3.py
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/launch_v3.py controls_seal_v3.py
# Require controls PASS and a valid SEALED FINAL_SEAL. A synthetic replay
# should stop here; this run's single Eye-read authorization is consumable.
# Only the authorized original run may then execute finalizer_v3.py once.
/Users/vycdev/eyeloop/venv/bin/python -B results/discriminator_ceiling_v3_20261029/report_v3.py
```

The Stage1 tolerance is standardized coefficient relative L2<=.001 and heldout
AUC absolute delta<=1e-6 on every accepted old cell; unchanged kNN predictions
must match exactly. Every legacy accepted penalty/neighbour selection matches.
The new Newton objective is summed cross-entropy plus slope-only lambda/2 L2,
with the same train-only standardization. Each fit certifies max full gradient
<=1e-8, stricter than the required1e-6, at cap5000. The independent objective
audit uses a row-wise probability-form gradient replay on saved final models.

The two pilot nulls are excluded from inference. The frozen main null count is
127, with128-training/64-test groups independently regenerated per replicate.
Namespaces, folds, learners, all grids, bootstraps, arms and every verdict rule
are in PROTOCOL_V3 and its pinned unchanged PROTOCOL_V2. The exposed old64 test
packet is only used for numerical equivalence. The main64 test is fresh and
generated after model serialization. PRIMARY remains out/logistic; all/logistic
controls the instrument. The six persistent pair p-values receive Holm6.

The serialized rehearsal injects fixed probabilities, SEPARABLE flags and
distance-reference fixtures into cloned models, then calls the actual locked
finalizer for all verdict branches and all9 omissions. It also calls that same
finalizer with the unmodified final model on a generated synthetic stand-in.
Second reads are rejected. Fixtures are instrument tests, not scientific data.

All main final-model/reference parameters are fixed before the Eye read. The
exclusive Eye lock is outside generated and is never removed. A copy of the
real input is never written into bulk storage. Descriptive probabilities and
typicality do not imply key/plaintext recovery or recovery-gate credit.

GENERATED_MANIFEST.json inventories ignored bulk only after all scientific
writers stop. CLOCK.jsonl records stage starts/checkpoints. Housekeeping writes
only this task's pending rows, not the shared ledger/map/README/AGENTS.
