# Reproduce step 2060

Use macOS arm64, Apple clang, repository Python with python-sat, and the pinned
step-2050 and step-2054 synthetic archives in this clone. The binder uses the
archived English and Finnish language tables. The inferrer receives a packet
with only the masked reset deck, nine glyph bodies, space site or null, maximum
move size and ranking seed. The inferrer does not open the language tables.
The controller retains answers and grades only after hashing the outputs.

Use a separate clone for a timed repeat. Set a new UTC and uptime anchor in
`START.json` through the following commands. A timed CPU cutoff can change how
many candidates a repeat emits. The tracked receipts identify the measured run.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p results/moveinfer_2060_20261129/generated/tmp
export TMPDIR="$PWD/results/moveinfer_2060_20261129/generated/tmp"
python -B - <<'PY'
import sys
sys.path.insert(0, 'scripts')
from ft1578_runtime import awake, utc, write
now = utc()
write('results/moveinfer_2060_20261129/START.json',
      dict(start_utc=now, anchor_utc=now, anchor_awake=awake(),
           awake_limit_s=12600, workers=2, lane=1, step=2060))
PY
python -B scripts/mi2060_run.py ledger
python -B scripts/mi2060_run.py reproduce
python -B scripts/mi2060_run.py gate_b
python -B scripts/mi2060_run.py pilot
python -B scripts/mi2060_run.py freeze
```

The stage-0 rebuild checks the hashes of the original reader, its repaired
successor, and the profiled binder that accepts a supplied move. The toy oracle
tests every size-two and size-three move with every filling of the toy holes.
For each move, it compares agreement through the first space and the clipped
word after it. It also checks that the learned suffix clauses preserve the
moves with full physical witnesses.

Run `stage2b` if the pilot falls short. The fresh `p5` command requires a
committed freeze present on origin main and a passing pilot. Run `stage2b` on
a failed P5, or `stage3` on a pass. Read `FREEZE.json` for the pinned seeds,
book inputs, solver constants and matched controls. The controller processes at
most two numerical children at a time. The stage receipts record UTC and elapsed
awake time. `STAGE*_SEAL.json` files pin generated inputs and outputs. The
post-seal row receipts pin generated answer sheets and selected legal reads.
