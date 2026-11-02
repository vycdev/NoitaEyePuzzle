# Reproduce step906

From repository root, Python3.12 stdlib and clang++ suffice; no installed scientific package is required. Public books are pinned in PINS.json at the unchanged 892 path. No raw Eye input is used. The exact commands use one serial worker and repository-local temporary storage:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/opening_depth_map_20261102/study906.py pins
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/opening_depth_map_20261102/study906.py pilot
```

The pilot intentionally exits nonzero with FAILED_CONTROL after writing the complete frozen comparison. Do not invoke the main factorial: its internal pilot gate also rejects execution. All original failed rows are retained, and no numerical reseeding or repair is authorized by this reproduction recipe.

```sh
TMPDIR="$PWD/results/opening_depth_map_20261102/generated" clang++ -O3 -std=c++17 -dynamiclib results/opening_depth_map_20261102/recount893.cpp -o results/opening_depth_map_20261102/generated/recount893.dylib
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/opening_depth_map_20261102/validate906.py
```

Validation checks all2048 saved pilot rows and creates16 paired validation nulls per cell/source (128total). These do not replace unrun confirmation nulls. Final receipts were built with finalize906.py; that script also performs the explicitly authorized lane1 ledger/map housekeeping. Do not run its ledger-folding step in a read-only reproduction. The failed initial root-renderer attempt has no completed row; its empty file is in generated/factorial_pilot/. Final row namespaces end in _r1. Seeds are literal906 plus stage/cell/source/index in study906.py; GL_COPY’s unchanged893 internal law seed uses namespace906|stage|TREE.

Bulk file SHA256/sizes appear in GENERATED_MANIFEST.json. Entire byte copies and AST preservation are in PINS.json. All main/new-law receipts are explicitly NOT_RUN because the task’s required pilot stopping rule forbids proceeding. Tree prices and confirmed law shares are unmeasured.
