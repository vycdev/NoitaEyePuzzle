# Reproduce the mandatory Stage A stop

Use the delivered commit, Node, clang++, and `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12). No installation is needed. `NOITA_DATA_ROOT` defaults to `/Users/vycdev/code/NoitaEyePuzzle`, read only. The source loader verifies the nine historical public-book pins listed in PROVENANCE.json. Do not invoke historical research CLIs or Eye adapters.

Preserve delivered receipts and generated inputs before a rerun. In a separate checkout, archive this task's old generated files inside that checkout's ignored generated storage, then create a new CLOCK_BASE.json with the current UTC `start_utc` and `anchor_utc`, one same-interpreter `time.monotonic()` sample, and cap_seconds10800. Retain the protocol, trial namespace, card and scorer unchanged; do not replace control seeds if a control fails.

Run from the repository root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8_run_20261029.py controls
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8_verify_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8_closeout_20261029.py receipts
/Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8_closeout_20261029.py manifest
```

Exactly128balanced trials begin at85000000, interleaving64ENand64FI via `balanced`. Jobs are trial-major, arm order m8/full/shuffled. Each arm uses the identical source. The shuffle seed is `202610298501+trial*313`. Per-message shuffles preserve exact output multisets; no no-double conditioning is imposed. The m8/full key generators and independent codec are copied from the authorized historical implementations. All output creation is exclusive, so reruns cannot silently replace packets.

The scorer's12numerical/structural ASTs are unchanged from step82. The worker checks supplied-key roundtrips before shuffling. Verification reads saved controls only, recompiles the copied step64 scope8counter under local TMPDIR, and checks eight saved packets. It reports the precision discrepancy diagnostically and preserves the frozen display-scored gate failure. Stages B–E must remain NOT RUN after this failure. No raw Eye input is used.

The driver exports one-thread numerical/UV pools, local temp/cache paths, and Node `--single-threaded --v8-pool-size=1`. One child is awaited at a time; do not parallelize this study. Stage A's1200-second and overall10800-second limits include verification and closeout. Run the artifact-budget check after staging only task-owned files. Do not run the shared map build or modify lane1's shared ledger files.
