# Replaying SITEPATH 1788

Use a disposable checkout of the result on Apple Silicon macOS, Python 3.12 with NumPy, and the Clang toolchain used by step 1783. The adapter rebuilds the pinned binaries and restores the three public Gutenberg copies by hash. Local products go to `generated/sitepath_1788/`. Run each command after the preceding one finishes.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, free_disk, read, utc, write
from sp1788_replay import OUT

start = read(OUT / "START.json")
start.update(start_awake=awake(), start_utc=utc(), free_bytes=free_disk())
write(OUT / "START.json", start)
for name in ("STAGE0_START", "STAGE1_START"):
    (OUT / f"{name}.json").unlink(missing_ok=True)
PY
python -B scripts/sp1788_replay.py
python -B scripts/sp1788_stage1.py develop
git restore --source=c339191c6 -- results/sitepath_1788_20261125/POWER_FREEZE.json
python -B scripts/sp1788_stage1.py holdout
python -B scripts/sp1788_summary.py
```

Restoring the published protocol after a development replay keeps the original pre-holdout commitment. The holdout command checks that protocol and the scorer sources against the pushed pins before drawing. CPU times and clock fields vary. The prior practice packets, known-key answers, native binaries and archived per-candidate pair scores are checked for identity. Use [SEEDS.json](SEEDS.json) for the individual draw seeds. The [rank CSV](SITE_RANKS.csv) uses `0..25` for `a..z` and `26` for space. A blank rank indicates a site outside the local candidate domain or a letter with zero prefix occurrences. In [the blocker CSV](BLOCKERS.csv), same-message nearest gaps use one-based message and zero-based clock, followed by the previous and next distances to the same glyph. The short shared-path columns include paths across a common prefix fork.
