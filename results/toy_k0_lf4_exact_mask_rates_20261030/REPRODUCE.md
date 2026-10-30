# Reproduction

Run from the repository root on macOS using one worker and Python 3.12. This repeats the exhaustive controls and pilot; the clock, timings and resulting work-rate estimate are expected to vary. It overwrites this task's owned result files. For an empty reconstruction directory, remove only its two owned files and its directory before running:

```sh
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from pathlib import Path
p = Path('results/toy_k0_lf4_exact_mask_rates_20261030/generated/empty_rebuild')
if p.exists():
    for f in p.iterdir():
        f.unlink()
    p.rmdir()
PY
mkdir -p results/toy_k0_lf4_exact_mask_rates_20261030/generated
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TMPDIR="$PWD/results/toy_k0_lf4_exact_mask_rates_20261030/generated" /Users/vycdev/eyeloop/venv/bin/python results/toy_k0_lf4_exact_mask_rates_20261030/experiment.py
```

Scientific counts, polynomials, statuses, witnesses and rate-table text are deterministic. Forecast timing and stop decision use a very loose bound; on substantially different hardware a run could follow a different branch. Code is frozen by hash in FREEZE.json. CLOCK.jsonl is append-only during reruns.
