# Reproducing the WindowDeck oracle

Use the frozen scripts and Apple clang, Python, Z3 and OR-Tools versions in
[PROTOCOL.json](PROTOCOL.json). On the continuously awake Mac, launch the
following from a disposable checkout. Its sibling lane 1 and lane 3
directories provide only the pinned public books and synthetic archive files
listed in the protocol and intake receipt. The experiment copies those files
under its own ignored generated directory.

```sh
PY=/Users/vycdev/eyeloop/venv/bin/python
"$PY" -B - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, utc, write
out = Path("results/windowdeck_2007_20261128")
out.mkdir(parents=True, exist_ok=True)
(out / "generated").mkdir(exist_ok=True)
tracked = ("START", "INTAKE_START", "INTAKE", "FREEZE_START", "PROTOCOL",
           "STAGE0_START", "DRAWS", "STAGE0")
for name in tracked:
    path = out / f"{name}.json"
    if path.exists():
        path.rename(out / "generated" / f"reference-{name}.json")
write(out / "START.json", dict(start_utc=utc(), start_awake=awake(),
                             awake_limit_s=12600, workers_max=2, lane=2))
PY
"$PY" -B scripts/wd2007_run.py intake
"$PY" -B scripts/wd2007_run.py prepare
"$PY" -B scripts/wd2007_run.py oracle
```

The known-key draw, exact score, exhaustive transposition test, fixed-move
replay verdict and detector windows are deterministic. The hot-start
search stops at a process CPU cap, so its final proposal count and best
state can vary with the build and machine. The generated sheet hashes and
source seeds are in [DRAWS.json](DRAWS.json). The local binary and bulk
output hashes are in [RETAINED.json](RETAINED.json).

The runner enforces the ordered stages before loading later search packets.
The only experimental ciphertext comes from the synthetic generator.
