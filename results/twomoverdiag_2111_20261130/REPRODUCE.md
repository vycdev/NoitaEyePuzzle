# Reproduce the practice diagnosis

Use the macOS Python 3.12 interpreter and backend listed in the Stage 0 receipt. Restore the 2108 solved practice sheet files, frozen Python bundle, known naming table and public book files at their pinned paths. The compiler commands and checked guard hashes are in `STAGE0.json`. Run in a fresh replay checkout with a new step output area.

```sh
td2111_python=~/eyeloop/venv/bin/python
mkdir -p results/twomoverdiag_2111_20261130/generated/tmp
PYTHONPATH=scripts "$td2111_python" -B - <<'PY'
from ft1578_runtime import ROOT, awake, free_disk, utc, write
write(ROOT / "results/twomoverdiag_2111_20261130/START.json",
      dict(utc=utc(), start_awake=awake(), hard_awake_seconds=14400,
           free_bytes=free_disk(), workers=2))
PY
"$td2111_python" -B scripts/td2111_run.py stage0
"$td2111_python" -B scripts/td2111_run.py stage1
"$td2111_python" -B scripts/td2111_baseline.py
"$td2111_python" -B scripts/td2111_close.py
```

The final Stage 1 launcher includes the recorded argument-handling correction. A clean replay omits the original rejected start and the two interrupted twin slices. The CPU limits can change SAT decisions near a phase boundary. Public book IDs, text URLs, normalizations, and frozen draw seed are in the fresh-sheet receipt. The per-sheet files summarize each measured call, including the last build or search interval and sampled conflicts. Keep the retained manifest for data and build verification.
