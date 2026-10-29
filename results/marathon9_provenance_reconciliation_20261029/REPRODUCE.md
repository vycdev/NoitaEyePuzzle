# Reproduce the bounded audit

From repository root on the specified clone layout, with Python 3.12, run the three new scripts in this order. They read only the frozen plan's exact historical paths and available Git objects, write only this task directory, and do not invoke historical code or regenerate any packet. Audit script rewrites its two 128-byte task-local dummy controls and receipt outputs. If files, Git refs or clones have since changed, results can differ; preserve this delivery before rerunning.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_provenance_reconciliation_20261029/step132_audit.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_provenance_reconciliation_20261029/step132_inventory.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_provenance_reconciliation_20261029/step132_independent.py
```

The first script validates a known-good manifest file, a correct dummy, one-byte mutation and missing dummy before processing; it stops a missing or mismatching branch. It compares the same first four per named arm selected in step116 and the saved serialized replay lines, and identifies the first 32 m16 reference packet and score rows. It does not validate a cipher, rescore packets or imply that receipt identity alone establishes past execution. The independent script streams SHA-256 afresh for every verified crosswalk row, separately checks the expected role counts and the four step92 manifest pins, and compares delivered receipts against their commit objects. The separate inventory checks only the named receipt path in the fifteen roots, HEAD trees, local reachable refs, and the original step95 delivery tree; it does not fetch or search unreachable objects.
