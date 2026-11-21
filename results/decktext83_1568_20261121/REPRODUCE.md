# Reproduce DECKTEXT83

From a disposable copy of this revision on Apple Silicon, with the already opened step 1560 pilot inputs, the step 1561 prose bodies and step 1551 local assets available at the paths in the [Stage 0 receipt](STAGE0.json), run:

```sh
export DT1568_RECEIPTS="$PWD/generated/dt1568/replay"
"$HOME/eyeloop/venv/bin/python" -B scripts/dt1568_run.py init stage0 stage1
"$HOME/eyeloop/venv/bin/python" -B scripts/dt1568_run.py stage2 stage3
```

If Stage 3 completes only the English case and reports `HARD_LIMIT`, run `"$HOME/eyeloop/venv/bin/python" -B scripts/dt1568_run.py stage3-resume` to give the outstanding Finnish case the available awake time. This leaves the completed case intact.

Use the pinned Python 3.12 and native PySAT build from the receipt, NumPy, and Apple clang++. The compiler command, readable source dependencies, per-plant seeds and source offsets, generated input sizes and SHA-256 hashes are in Stage 0. The compiler rebuilds only the 83-card floor-reader root adapter. Each count and timed solve runs alone. Use a disposable checkout because the commands regenerate the task's ignored packets and solver output. The alternate receipt directory preserves the tracked run records.

The archived formula inputs are the already opened `pilot-fi1/full.txt` and `pilot-fi1/root.json` from step 1560. The prep script reads the other dependencies through exact local paths. It verifies both frozen and wide mask builders against the [published formula hash](../untiedgate330_1560_20261121/STAGE0.json).

Check [Stage 1](STAGE1.json) for exact count reproduction. Native search timing can vary with other work on the Mac. The individual search receipts retain their caps, statuses, peak RSS, and hashes for the raw synthetic certificates kept in ignored storage.
