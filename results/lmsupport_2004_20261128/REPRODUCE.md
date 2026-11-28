# Replay step 2004

Use macOS, the repository Python 3.12 environment and the compiler pinned in [FREEZE.json](FREEZE.json). The freeze identifies the exact step 1981 and step 1966 synthetic inputs, the four development books, and the step 2000 model tables and public training books. The step 2000 paths point to lane 3 and are read-only. The practice packet and baseline-glyph paths point to existing lane 2 data. Keep those paths available or update the paths in a separate replay freeze while preserving the expected SHA-256 values.

Verify a retained run without launching the solver.

```sh
~/eyeloop/venv/bin/python -B scripts/ls2004_audit.py
```

For full regeneration, use a disposable checkout with the pinned inputs and an empty step-local generated directory. Keep the original receipts and run clock. In the replay checkout preserve the committed freeze and erratum, replace its local clock with a fresh start and regenerate the binary and archived baseline wire.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import subprocess
from ft1578_runtime import awake, environment, utc, write
from ls2004_data import BIN, COMPILE, ROOT, START, WORK
from ls2004_run import baseline_inputs
environment(WORK)
write(START, dict(start_utc=utc(), start_awake=awake(), hard_awake_seconds=14400, workers=2))
subprocess.run([*COMPILE, ROOT / "scripts/ls2004_v1.cpp", "-o", BIN], check=True)
baseline_inputs()
PY
~/eyeloop/venv/bin/python -B scripts/ls2004_run.py run
```

Remove the step-local `TOYS.json` in the replay checkout before replaying if you want the full exhaustive oracle rerun. The controller otherwise reuses the passing receipt. The original freeze, intake correction and power decision remain unchanged in the evidence checkout. A different compiler build can produce a different binary hash and needs a separate replay freeze. CPU timings and timed receipt hashes can differ.

After regeneration, replace only the replay checkout's `SUPPLIED_REPLAYS.json` by running the audit with `--write-missing` after removing its copied receipt. The finite support seeds, scoring permutation seed, language table bytes and completion rules determine the scores. The guided and fresh stages were gated. They were not exercised on full-size inputs in this run.
