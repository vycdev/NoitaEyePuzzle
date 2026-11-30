# Reproduce the step 2107 practice pilot

Use the owner's macOS Python 3.12 environment and Clang. The frozen protocol
identifies the archived synthetic packets, published geometry, source scripts,
archived solver builds, and public-domain lexicon books by SHA-256. Keep these
inputs read-only. The retained manifest lists the ignored task outputs needed
for downstream use.

Replay in a fresh checkout with the same path for the pinned archived build
install name. Restore the ignored archived inputs from their pinned local
copies. The following commands write new receipts in the replay checkout.

```sh
bf2107_python=~/eyeloop/venv/bin/python
"$bf2107_python" -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from bf2107_runtime import OUT, awake, free_disk, utc, write

write(OUT / "START.json", dict(utc=utc(), start_awake=awake(),
                              limit_awake_seconds=14400, free_bytes=free_disk()))
PY
"$bf2107_python" -B scripts/bf2107_run.py stage0
"$bf2107_python" -B scripts/bf2107_run.py freeze
"$bf2107_python" -B scripts/bf2107_run.py stage1
"$bf2107_python" -B scripts/bf2107_run.py stage2
"$bf2107_python" -B scripts/bf2107_close.py exact5
"$bf2107_python" -B scripts/bf2107_close.py retain
```

Before replay, remove the copied task protocol and its freeze hash from the
fresh checkout so the freeze command can write new receipts. Compare the
recreated lexicon and native build with the originals. Counts and ranks are
deterministic across the pinned environment. CPU timings and projections vary
with timing. Stage 2 checks the pilot thresholds before it launches any reader.
The run uses only the pinned practice sheets and their matched shuffles.
