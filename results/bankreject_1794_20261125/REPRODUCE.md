# Replay step 1794

Use an Apple Silicon macOS checkout with Python 3.12, NumPy, python-sat with CaDiCaL 1.9.5, and Clang. Run in a disposable checkout with this repository's history. The scripts regenerate synthetic packets from the public books and seed records used by 1789. Copy the pinned public text files into `generated/bankreject_1794/sources/` or let the replay retrieve the same public editions. The sources and candidate lists are checked against the 1788 and 1789 receipts. No Eye ciphertext is needed.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
mkdir -p generated/bankreject_1794/tmp
printf '*\n' > generated/bankreject_1794/.gitignore
export TMPDIR="$PWD/generated/bankreject_1794/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
python -B - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, free_disk, utc, write
out = Path("results/bankreject_1794_20261125")
for name in ("REPLAYS.json", "LISTS.json"):
    (out / name).unlink(missing_ok=True)
write(out / "START.json", dict(start_utc=utc(), start_awake=awake(),
    free_bytes=free_disk(), stage0_limit=1500, hard_awake_seconds=12600, workers=1))
PY
python -B scripts/bk1794_replay.py
python -B scripts/bk1794_develop.py
python -B scripts/bk1794_develop.py bracket
```

An interrupted replay checks and reuses previously verified lists. The 25-minute timer remains tied to the original start. The helper rebuilds the 1789 bank library with its recorded Mach-O install name and verifies its byte pin. The faster replay retains the score, search, and tie rules. It prunes invalid beam entries before adding their scores, caches unchanged row evidence, and compares observation positions after composing each message's deck histories. Each output must match its historical byte count and SHA-256.

The rejector uses a common reset across all opening windows. The other short paths impose necessary constraints on the same move rows. The whole-prefix check certifies feasible banks by independently re-encrypting all 840 supplied letters. The circuit exposes only the supplied letters, glyphs and candidate sites. CPU caps can change the observed split across hardware. The small exhaustive oracles are deterministic. Development lists include the two archived diagnostic shuffles.

The last command narrows the opening-length probes on the ten leading development alternatives after the power gate stops. It uses the same original awake deadline.
