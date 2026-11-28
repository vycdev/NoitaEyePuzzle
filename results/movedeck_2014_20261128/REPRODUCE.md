# Reproduce step 2014

Use macOS, Apple clang, and the Python 3.12 puzzle environment with SciPy. The
step 2008 archives are read from lane 2 and step 2000 archives from lane 3.
The archived protocol and seal receipts identify the required files, model
tables, and checksums. The step 1999 public books use their existing local
archive. All newly generated files go in this step's ignored directory.

In a checkout of the protocol commit, initialize a new awake clock and run
the commands in order. The checkout should have no later results receipts.

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
mkdir -p results/movedeck_2014_20261128/generated/tmp
PYTHONPATH=scripts python -B - <<'PY'
from ft1578_runtime import ROOT, awake, free_disk, utc, write
out = ROOT / "results/movedeck_2014_20261128"
write(out / "START.json", dict(utc=utc(), start_awake=awake(), limit_s=12600,
                              free_bytes=free_disk(), max_workers=2))
PY
python -B scripts/md2014_run.py intake-run
python -B scripts/md2014_run.py freeze
```

The original freeze was committed before Stage 2. When replaying with a new
clock, commit the regenerated protocol with its new timestamps and binary
pins before starting the panel. Run `python -B scripts/md2014_run.py pilot`.
Run `python -B scripts/md2014_run.py fresh` only if the pilot passes.

Exact neighborhood sets are deterministic when exhausted. Stage 2 and
Stage 3 use process CPU budgets, so proposal counts and selected decks can
vary across machines and schedules even with identical seeds. Keep the
per-case raw inputs, outputs and witnesses to reproduce the reported grades.
