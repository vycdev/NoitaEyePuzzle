# Replaying control proof step 2106

The opened synthetic input pins and engines are in [PREREG.json](PREREG.json).
The archived paths are relative to lane 1. The replay reads them there and
writes only under this clone. Both frozen 2097 and 2100 builds use the pinned
PySAT backend and the native guard files. The run used the Mac uptime clock
and one worker.

A fresh benchmark needs a fresh output area and a fresh `START.json` with
`utc`, `awake_start` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, and
`awake_cap_s` of 14,400. Keep the original receipts. Invoke these stages in
order with the Mac Python 3.12 environment.

```sh
cp2106_python=~/eyeloop/venv/bin/python
export TMPDIR="$PWD/results/controlproof_2106_20261130/generated/tmp"
mkdir -p "$TMPDIR"
"$cp2106_python" -B scripts/cp2106_intake.py
"$cp2106_python" -B scripts/cp2106_engine.py
"$cp2106_python" -B scripts/cp2106_reset.py
"$cp2106_python" -B scripts/cp2106_run.py plan
"$cp2106_python" -B scripts/cp2106_run.py safety
"$cp2106_python" -B scripts/cp2106_control.py
```

The recorded control run started with the preregistered runner through W4
size 15, then used the last command with the measured interruption charge
and extra CPU headroom recorded in `CONTROL_CAP_ADJUSTMENT.json`. The last
command alone uses the extra headroom for all sizes in a fresh run.

The third command is the fixed Stage 0b check. It verifies the two committed
glyph-table hashes against step 2101 and includes the first glyph at age zero.
The other commands use synthetic sheets. The proof checker is built locally
from the pinned upstream DRAT-trim source recorded in [CHECKER.json](CHECKER.json).
A cap returns UNKNOWN.

Each fixed-width certificate consists of a packet hash, a width, the ordered
extra glyph anchors, a CNF hash and the DRAT trace. A successful trace ends by
deriving the empty clause for that width. The benchmark invokes the separate
DRAT checker before writing KEYLESS. A later replay reconstructs the exact
CNF from the packet and anchor list, checks both recorded hashes and runs
DRAT-trim again. Run it with the sheet name and the certified width.

```sh
"$cp2106_python" -B scripts/cp2106_replay.py tree-shuffle 16
```

For the clock-zero proof, the original CNF and DRAT are retained, allowing a
check without opening the glyph tables.

```sh
cp2106_work=results/controlproof_2106_20261130/generated
"$cp2106_work/build/drat-trim" "$cp2106_work/clock_zero/full/formula.cnf" "$cp2106_work/clock_zero/full/refutation.drat"
```

The exact model defines the space reader at site 0, separated reader sites,
and one forward map on the advanced deck with exactly the declared support.
The space card leaves site 0 for an off-bank site. All crib tokens share one
assignment of reader sites across bodies. Root positions are a permutation.
A card follows ordinary rotation between spaces and the shared forward map
at space. The initial formula contains exact paths for every crib cell and
necessary short-interval constraints in the suffix. Each additional anchor
is an exact physical constraint. Formula UNSAT therefore excludes every legal
full-sheet key. A SAT candidate is accepted only after independent full-sheet
re-encryption with the declared support and crib.
