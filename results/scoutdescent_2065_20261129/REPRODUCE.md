# Reproduce step 2065

Use the lane 3 checkout, Apple Clang 21 and the local Python 3.12 puzzle environment. Use a fresh step-owned results directory in the reproduction checkout. The step uses synthetic inputs.

The builder verifies the sources and archived hashes from step 2064's `STAGE0.json`, step 2056's `STAGE0.json`, and step 2012's `FREEZE.json`. It uses step 2064's generated named reader source, its step 2062 header snapshot, and step 2056's two recorded language tables. The four archived development sheets and fragment pool are pinned in step 2064's `RETAINED.json`. The archived read uses `en2-d4-0` from the step 2064 pilot commitments. Stage 1 uses the framing, corpus and earlier fragment files pinned by step 2062 and the step 2064 development fragment pool. The scramble uses the step 2059 sampling and derangement law with step 2065 seeds.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
import time

path = Path("results/scoutdescent_2065_20261129/START.json")
with path.open("x") as stream:
    json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),
                   uptime_s=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                   hard_awake_s=12600), stream)
PY
~/eyeloop/venv/bin/python -B scripts/sd2065_run.py stage0
# Run stage1 only when STAGE0.json records PASS.
~/eyeloop/venv/bin/python -B scripts/sd2065_run.py stage1
```

The scout builds from the pinned co2012 source with a supplied space site, widths 8–16 and a candidate recorder. The compatible size-16 phase and subsequent fixed and flexible phases keep the native proposals and acceptance rule. The recorder ranks full candidates by the sum of the nine legal replay prefixes, then by bank hits on the complete forced path. Bank hits after a break are one-step checks and do not certify a full re-encryption. A prelude refusal exposes zero move edges. Its fallback completes the empty partial move with identity and enters legal descent through a single transposition. The fallback has no admissible scout width.

The exact scorer's move and deck neighborhoods alternate until score zero, two successive unimproved sweeps or the CPU deadline. Every accepted edit comes from a completed sweep. At most three seeds enter descent and the least final score wins, with scout order breaking ties. The solver receives only the input packets. Each panel writes input and evaluator hashes before running and hashes its final files before the evaluator compares planted answers. This is packet separation within the same checkout. CPU-based epoch boundaries can change the candidate trajectories across repeats.

If Stage 1 passes, run `freeze`, commit and push the source and protocol, then run `stage2`. The gate command verifies the committed protocol against `origin/main` before generating fresh sheets. Run `stage3` only if Stage 2 passes. Run `closeout` to pin the ignored artifacts. [Retained files](RETAINED.json)
