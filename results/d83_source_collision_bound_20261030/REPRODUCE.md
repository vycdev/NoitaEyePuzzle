# Reproduction

Use Python3.12 and Node24 (original versions3.12.15 and24.21.0). This task's
harness uses standard libraries only. Historical public source/encoder files
are SHA-pinned in INPUTS.json; the nine public books must match those bytes.
No private fixture, Eye input, package installation or network access is needed.

From repository root, a fresh serial reproduction that preserves every
original artifact is:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/d83_source_collision_bound_20261030/reproduce554.py
```

It creates an ignored generated/reproduction_TIMESTAMP replica containing only
the exact input closure and frozen harness, starts a separate reproduction
clock, and runs theory, calibration/selection, pilot, and main with the same
seeds. Seven scientific JSON outputs must compare canonically. Timing receipts
and absolute runtime IO paths are not expected to be byte-identical. The
original task's clock, input pins and science files are never changed. This
complete optional replay helper was syntax-checked; the original run instead
validated all520 packets independently and replayed18 source seeds plus416
key seeds, avoiding an unnecessary second full experiment.

The original stage commands, run sequentially with caches/temp under generated,
were:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/d83_source_collision_bound_20261030/theory554.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/d83_source_collision_bound_20261030/study554.py init
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/d83_source_collision_bound_20261030/study554.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/d83_source_collision_bound_20261030/study554.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/d83_source_collision_bound_20261030/audit554.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/d83_source_collision_bound_20261030/collision_decomposition554.py
```

These original commands intentionally refuse to overwrite generation files and
use the original run's hard clock. Use the replica helper for later replay.
The post-main audit/decomposition does not change prospective science. A
receipt-label clarification records that two theory totals retain p13 only;
the complete totals are1,456 products and11,232 relative transitions. The
original sealed theory receipt remains unchanged.

Namespaces/bases:554000000; calibration554010000; pilot554100000;
main554200000. Calibration16 groups/book; pilot8 blocks of9 books; main32
standard groups cyclic over books. Each stage is paired across arms. Selection
and interval/verdict rules are in PROTOCOL.json. Generated bulk paths, sizes
and hashes are in MANIFEST.json; original source dependencies and own scientific
code hashes are in INPUTS.json, PILOT_FREEZE.json and MAIN_FREEZE.json.
