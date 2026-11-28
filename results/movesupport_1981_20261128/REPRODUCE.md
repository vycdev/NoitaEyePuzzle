# Replay step 1981

Use macOS, Clang and the puzzle Python 3.12 environment. Run from a
disposable checkout. The frozen input allowlist and support-only solver
settings are in [FREEZE.json](FREEZE.json). To restore missing historical
synthetic inputs, see the [step 1976 replay](../cribcontent_1976_20261128/REPRODUCE.md)
and [step 1965 replay](../spacefree_1965_20261127/REPRODUCE.md).

To reproduce intake and the exhaustive toy comparisons, remove the replay
checkout's `START.json`, `STAGE0_START.json` and `STAGE1_START.json` for this
step. The commands create fresh clock and comparison receipts.

```sh
py=~/eyeloop/venv/bin/python
"$py" -B scripts/su1981_run.py intake --start "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$py" -B scripts/su1981_toys.py
```

Restore the archived `TOYS.json` before the frozen pilot. Recreate the K24
wires if they are missing. The controller checks their digests before dispatch.

```sh
PYTHONPATH=scripts "$py" -B - <<'PY'
from su1981_run import WORK, development, prepare
for tag, packet, _ in development():
    prepare(WORK / "K24" / tag, packet)
PY
"$py" -B scripts/su1981_run.py run
```

The frozen run requires its committed protocol to be in the history of
origin main. The binary is pinned to the original Clang build. If a
different Clang version emits a different binary, reproduce the experiment
under a separate freeze and record the compiler and binary hash. CPU-capped
cases can visit different numbers of nodes. The native solver sees only
the supplied support, ciphertext, crib and neutral ranks. The controller
hashes the outputs before grading with the synthetic answers.

After the K24 gate passes, remove the replay checkout's
`STAGE2_START.json` for this step and use the seed commitment
[STAGE2_FREEZE.json](STAGE2_FREEZE.json). Restore the archived
`STAGE1.json` and `STAGE2_TOYS.json` to match that commitment.

```sh
"$py" -B scripts/ss1981_run.py run
```

The score runner verifies the four corpus hashes, draws the six panels
from the frozen inputs and seeds, and passes only scrubbed crib and
ciphertext packets to the scorer. It seals the scores before looking up
the ranks of the planted positions. Replay timings and JSON file hashes
containing timings can differ across runs.
