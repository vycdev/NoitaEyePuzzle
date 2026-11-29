# Replay step 2050

Use macOS arm64, Apple clang, and the repository's Python 3.12 environment with
NumPy and SciPy. Run from the repository root. The stage receipts report process
CPU seconds and elapsed awake time separately. CPU-timed searches can take
different trajectories at different execution speeds.

The committed freeze pins the generator, both step-2012 language tables, the
exact source and build, the source books, the hole orders and the grading rule.
The two public books and language tables were copied from the pinned step-2012
archive in lane 2. The archived English correctness check uses that archive's
synthetic EN1 answer and native transcript, with both files verified against
the step-2012 receipts. See the retained-file manifest for the local copies.

To rebuild both readers and check the complete toy key sets:

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from dh2050_run import BUILD, load_assets, build
load_assets()
build(BUILD)
PY
results/deckholes_2050_20261129/generated/build/dh2050-toy
```

For a fresh timed replay of the frozen protocol, work in a separate clone with
its own generated directory. Check out the freeze commit, rebuild the assets
above, and update only the clone's working copy of
`START.json` to the new UTC and `CLOCK_UPTIME_RAW` anchors. Keep the prior
receipts and outputs separately. Run these stages from the clone:

```sh
# Optional archived EN1 comparison before the 1,800-awake-second Stage 0 cap.
python -B -c 'import sys; sys.path.insert(0, "scripts"); from dh2050_run import archive_check; print(archive_check())'
python -B scripts/dh2050_run.py stage1
# Open stage2 only after the stage1 receipt records PASS.
python -B scripts/dh2050_run.py stage2
```

To replay an individual retained packet, copy its `.in` file, replace the last
field on the first line with a future `CLOCK_UPTIME_RAW` cutoff, then pass it to
`generated/build/dh2050-v1` on standard input with `generated/en.lm` and
`generated/fi.lm` as arguments. A deck entry of `-1` leaves that starting
position unbound. The width, reader bank and letters are withheld from the
worker. Solver outputs were hashed before the evaluator wrote the corresponding
answer files. The runner grades the last improving full witness and checks
every emitted full witness by two independent replay implementations.
