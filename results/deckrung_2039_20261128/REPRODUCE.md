# Reproduce the deck rung pilot

Use macOS on arm64 with Apple clang and the puzzle's Python 3.12 environment.
The runner uses these named synthetic assets.

- The four packets, flags, normalized key references and historical input wires
  under lane 3's `results/movefirst_2023_20261128/generated/stage1/`, plus their
  archived practice plaintexts under lane 3's
  `results/spacedeck_2019_20261128/generated/stage2/`.
- The four Gutenberg texts, original synthetic source offsets and two language
  tables identified by the step 2000 protocol and stage-1 receipt. Local and
  lane 3 paths are checked against the committed fingerprints.
- The published opening shape and repaired window geometry read from the
  step 1850 and 2013 receipts. No game glyph packet is involved.

Use a clean worktree for the replay. Move the original step receipts out of the
replay worktree first, or keep copies. Set a new measured awake start.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, utc, write
write("results/deckrung_2039_20261128/START.json",
      {"utc": utc(), "start_awake": awake(), "awake_cap_s": 10800, "max_workers": 2})
PY
~/eyeloop/venv/bin/python -B scripts/rg2039_run.py stage0
~/eyeloop/venv/bin/python -B scripts/rg2039_toys.py
~/eyeloop/venv/bin/python -B scripts/rg2039_rungs.py
~/eyeloop/venv/bin/python -B scripts/rg2039_rungs.py audit-layout
```

Rung and shuffle seeds use the identifiers visible in the scripts. Only the
four archived practice answers enter the rung comparison. The six fresh
solver packets and the answers live in distinct ignored folders. The native
rung fitting inputs contain the 1,027 glyphs, normalized move and masked
binary space flags. A fit retains its first valid deck and stops once it
proves a second solution or finishes looking. CPU caps can change observed
node counts on a replay.
