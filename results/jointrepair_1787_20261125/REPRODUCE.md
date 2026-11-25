# Replaying the site-menu check

Use a disposable checkout of the result with the Apple Silicon Clang toolchain and the Python 3.12 environment used by step 1783. The driver reads the named pushed pins and writes fresh receipts to this result directory. Set an awake-clock origin and preserve the frozen upstream revision.

```sh
python -B - <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
from ft1578_runtime import awake, free_disk, read, utc, write

out = Path("results/jointrepair_1787_20261125")
start = read(out / "START.json")
start.update(start_awake=awake(), start_utc=utc(), free_bytes=free_disk())
write(out / "START.json", start)
(out / "STAGE0_START.json").unlink(missing_ok=True)
PY
python -B scripts/jr1787_stage0.py
```

The driver restores the three pinned public Gutenberg sources into `generated/jointrepair_1787/sources/`. No copied native binaries or lane 2 outputs are required. A reproduction checks fresh timings separately from packet and build-byte identity. The complete used-letter rankings, occurrence counts, first-versus-second margins and all coverage cells appear in [Stage 0](STAGE0.json). Candidate rows are `[hard violations, soft cost, rotated site]`, with smaller scores preferred. The per-case `by_margin` order selects eligible 840-letter sites. The fitted anchor has one candidate and no margin.
