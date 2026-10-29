# Step229 synthetic screen reproduction

Python3.12 with numpy/scipy, Node and standard libraries only; no package installation in this run. Set numerical pools1, `PYTHONDONTWRITEBYTECODE=1`, `NOITA_DATA_ROOT` to the repository root and TMPDIR/cache to this task's ignored generated directory. Runtime workers inherit nice+5 and use `node --single-threaded --v8-pool-size=1`. No subagents. The controller is idle while its one serial worker runs.

Preserve historical outputs. For exact deterministic replay, use frozen job files from generated/ or rebuild the jobs from `run.py` (balanced trial scan from229000000 for32pilot groups,229100000 for128main groups). Rerun the worker into a **new ignored destination** with a fresh deadline; compare all packet fields. Eight such exact seed replays are included. Never regrade the saved original runs. A new authorized replication needs its own output path, namespace and clock; do not overwrite this task.

Original serial sequence, after the separate ledger-fold commit:

```
node --single-threaded --v8-pool-size=1 results/joint_corner_encoder_20261029/tiny.cjs results/joint_corner_encoder_20261029/TINY.json
python results/joint_corner_encoder_20261029/prepare.py
python results/joint_corner_encoder_20261029/rehearse_controller.py
python results/joint_corner_encoder_20261029/freeze.py
python results/joint_corner_encoder_20261029/run.py pilot
python results/joint_corner_encoder_20261029/run.py capability
python results/joint_corner_encoder_20261029/run.py main
python results/joint_corner_encoder_20261029/run.py validate
python results/joint_corner_encoder_20261029/run.py finalize
```

`main` writes an explicit NOT_RUN receipt after either binding stop. The validation still runs on all generated pilot packets. `finalize` works for pilot stops, power stops and all verdict branches, rehearsed with saved214 payloads before sealing. Positive routing perturbations have zero scientific credit. Generated job lists, full plaintext/ciphertext/key packets, dry-run reports, logs and scores remain ignored, with hashes/sizes in GENERATED_MANIFEST.json. Compact CASES.csv contains all packet scalar values and surviving copy fractions. Historical inputs are exact-path authenticated in PRECHECK.json; the lane2 generator is byte-identical to the pinned local runtime. No Eye inputs or step224 outputs are used.

Housekeeping: `python scripts/build_research_map.py`, `node tests/test_research_map.cjs`, stage explicit owned outputs, `python scripts/check_artifact_budget.py`, commit, `git push origin main`; on rejection `git pull --rebase` then push. Pending modify/delete conflicts require folding the revised finished handoff with a new hash marker while preserving the original version and receipt; running-step handoffs stay pending.
