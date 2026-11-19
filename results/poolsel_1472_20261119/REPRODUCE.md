# Reproduce POOLSEL716

Use the owner's Apple Silicon Python 3.12 environment (`~/eyeloop/venv/bin/python -B`), the listed read-only opened archives, and the 1412 scoring assets. The 1466 native root source is pinned at `2c8154cd2`. Run each command in lane 3. Preserve the original receipts by using new local output paths for any independent reproduction. Gate receipt commit boundaries are part of the experiment.

1. Run `scripts/ps1472_runtime.py` to build the native root helper and check the published 1466 en0 root domains.
2. Run `scripts/ps1472_refill.py` to retrieve full witness streams from the archived 1412, 1465 and 1468 native runs. It matches each original distinct-text ordinal, order-four score, order-five score and digest, disregarding reconstruction timing. The 1465 pilot uses the verified prefix of its panel stream. The filter in `cases()` reads only already graded cases.
3. Run `scripts/ps1472_archive.py compact clausefresh endrepair layout gate style`, then `scripts/ps1472_archive.py close`. The 1460 source is lane 1. The 1453, 1459 and 1466 native files are in lane 2. The 1412, 1465 and 1468 files are in lane 3. Archive formats, paths and cutoffs are recorded in the loader and receipts. The 3/8 native rank-only rows lack a replay witness and are recorded separately from the complete certified pools.
4. Run `scripts/ps1472_dev.py register` and commit the registration before `scripts/ps1472_dev.py evaluate`. Commit any resulting C2 freeze before `scripts/ps1472_dev.py opened`.
5. Run `scripts/ps1472_diagnose.py` after the opened check to verify the frozen decisions and identify the cuts behind the two abstentions. The opened check stopped admission to the fresh gate.
6. Run `scripts/ps1472_close.py` for the task-local manifest and resource summary. The compiled binaries, caches, plaintext arrays and witness streams are local generated artifacts.
