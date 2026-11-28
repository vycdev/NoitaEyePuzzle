# Reproducing step 2008

Use the macOS Python 3.12 environment and Apple clang listed in [PROTOCOL.json](PROTOCOL.json).
The stage commands below are ordered. Each later command checks its predecessor's gate.
In a replay checkout of the frozen commit, use the step 2007 generated archive and
public source files listed in [INTAKE.json](INTAKE.json). The commands use only named
archive files and synthetic framing. The solver reads ciphertext packets on stdin
and returns decks, moves, a space site and objective metrics.

```sh
PY=/Users/vycdev/eyeloop/venv/bin/python
"$PY" -B - <<'PYTHON'
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, utc, write
out = Path("results/windowbank_2008_20261128")
(out / "generated" / "tmp").mkdir(parents=True, exist_ok=True)
write(out / "START.json", dict(start_utc=utc(), start_awake=awake(),
                             awake_limit_s=12600, max_workers=2, lane=2))
write(out / "INTAKE_START.json", dict(utc=utc(), awake_s=0))
PYTHON
"$PY" -B scripts/wb2008_run.py intake
"$PY" -B scripts/wb2008_run.py freeze
# Commit and push the protocol and pinned sources before a new draw.
"$PY" -B scripts/wb2008_run.py oracle
"$PY" -B scripts/wb2008_run.py ceiling
"$PY" -B scripts/wb2008_run.py withheld
"$PY" -B scripts/wb2008_run.py chained
```

To regenerate from an already-pushed protocol, restore its pinned binary, detector,
source files and reader models at the manifest paths. Start from a checkout without
the later stage receipts. Replace the historical startup clock with a fresh one
in that checkout before the stage commands. The seed recipe and source offsets in
the draw receipts reproduce the sealed packets and answer keys. Stop at the first
nonpassing gate, including when replaying a historical run.

The legality test and exhaustive neighbourhood counts are deterministic. Native
search budgets use process CPU time. Proposal counts and selected keys at a CPU
cutoff can vary with scheduling and machine speed.
