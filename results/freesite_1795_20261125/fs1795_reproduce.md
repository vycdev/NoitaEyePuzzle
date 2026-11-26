# Replay the free-site practice study

Use Apple Silicon macOS and the loop's Python 3.12 environment with NumPy, SciPy and python-sat. The 1789 bank fitter, 1779 reader assets and nineteen proposal starts are unchanged. All generated files are written under `generated/freesite_1795/`. The pinned public sources can be restored from the named files in other lanes or from the original public URLs.

From a disposable replay checkout, preserve its archived task receipts under ignored storage and use a new awake clock. Keep `fs1795_rule.json` in the results directory. For a resumed run on the original Mac use its recorded clock and receipts.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
import fs1795_replay
from ft1578_runtime import utc
fs1795_replay.WALL_START = utc()
fs1795_replay.start()
PY
python -B scripts/fs1795_replay.py
python -B scripts/fs1795_run.py stage0
python -B scripts/fs1795_run.py stage1
```

The first command that does fitting rebuilds the pinned native assets, replays the 15 development packets, checks their source and input digests, then regenerates the 15 ranked lists and the pilot shuffle list. The separate `python -B scripts/fs1795_replay.py additional` command regenerates the rest of the 1789 standard lists. List digests are compared by filename with the 1789 receipts.

Stage 0 passes only after the exhaustive small-deck comparisons, the archived witness, a fresh fixed-site round trip, all 30 included planted-key SAT checks, and at least 12 of 15 covered development decks. Stage 1 opens no fresh answers and allows 900 reader CPU seconds per case. Replaying the same work counts can take a different number of CPU or awake seconds. The menu rule and its hash were recorded before the fit ran.

The reader uses a cyclic grid with advance by one, one read site and one shared L1249 move row per letter, one reset permutation, and guard clauses for each selected emission. A legal model can be checked independently against all nine ciphertext arrays. The reset-proof control uses identical supplied histories to derive a contradiction independent of sites and moves.

Every solver child is checked for a minimum of 6 GiB on disk before launch and uses the pinned 5 GiB Mac task-footprint limit. Native proposal starts retain their historical work counts. Read the per-case timing records for charged CPU, cap status and process reaping.

After a passing pilot, the opened controller verifies its named public-source roster, pushes the protocol before drawing, and runs the four plants and suffix shuffle. Its early reader allowance is part of the frozen 900 CPU seconds. The fallback runs the remaining proposal starts and uses the remaining reader budget. The solver sees only masked packets. The evaluator reads the locked answers after all five decision records reach origin.

```sh
python -B scripts/fs1795_fresh.py
```

The source roster records the original public mirror bytes and local UTF-8 file digests. For an offline reproduction, pass an explicit verified roster to the opened controller. The decision receipt labels any case cut off by the awake limit. Its frozen procedure can be applied to a new preregistered cohort.
