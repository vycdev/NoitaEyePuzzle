# Completed-subset reconstruction and stopped-pilot preservation

This delivery is a **stopped checkpoint**, not a full 64-pair audit. See `STOP.json` and the report. Do not run `audit.py main`, rerun its pilot, change its frozen H-equality assertion, or reinterpret the failure as a passed gate. A fresh owner/orchestrator task is needed for a corrected prospective historical audit.

Dependencies are Python 3.12, NumPy, Node, and the Python standard library. Exact versions/platform are recorded in `FREEZE.json`; no packages were installed. Every computational stage is sequential. The only executed producer closure is the byte-pinned `block_null.cjs` and extracted RNG in `encoders.cjs`. Source code outside that closure is not loaded. The production RNG retains namespace370000000 so historical paths match; artificial trial IDs use428000000+.

To rebuild the **completed artificial science only**, using a fresh alphanumeric tag:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/protected_block_null_law_redteam_20261030/reconstruct_completed.py NEWTAG
```

This creates empty task-owned `generated/completed_rebuild_NEWTAG/`, checks every scientific code pin in `FREEZE.json`, regenerates the six carriers and their exact graph/count laws, eleven serialized artificial trace jobs, independent replay comparisons, sensitivity and UNKNOWN controls, all horizon tables and generated scientific prose. It checks all26 products against the committed `ARTIFICIAL_MANIFEST.json`. It does not execute historical nulls or resume the pilot. The production input is reauthenticated/re-exported only, as requested, and checked against the committed `INPUT_EXPORT.json` receipt. No retained ignored products from this run are required; the lane6 producer packet and its pinned metadata remain necessary. Do not create artificial historical replay credit.

The reproduction clock in the original controller enforces this run's four-hour deadline. For a later independently authorized reconstruction, import its frozen `build_artificial` and `verify_freeze` functions from a small new controller with the new task's clock rather than changing `audit.py` or claiming the original time window remains open. This preserves all frozen scientific bytes.

`ARTIFICIAL_MANIFEST.json` authenticates current frozen development science. `GENERATED_MANIFEST.json` lists actual sizes/SHA-256 for all retained task-owned generated products, including pre-freeze development iterations, deliberate corrupted copies, the failed pilot's four raw JS traces, and the completed-subset reconstruction. Earlier development428 artifacts are superseded by development428b; their differing hashes are not a failed reconstruction of the final frozen implementation. Deliberately corrupt directories are control artifacts, not alternative results. Load-dependent durations and clock receipts are kept outside deterministic scientific comparisons.

The original producer packet path, source pins and authentication hash are in `SOURCE_PINS.json` and `STOP.json`. Read-only producer inputs must remain available at the pinned lane6 location for authentication. No corpus, source factory, plaintext, key, score or historical answer is necessary. The report's hypothetical uniformity counterexamples apply only to the stated tiny stochastic models; no literal PRNG population or full-size N83 distribution is certified.
