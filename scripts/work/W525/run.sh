#!/bin/sh
# From repository root. Runs serially, never reads Eye labels after calibration failure.
set -eu
d=scripts/work/W525
g=generated/work_W525
r=results/work/W525
mkdir -p "$g" "$r"
export TMPDIR="$PWD/$g" PYTHONDONTWRITEBYTECODE=1
for prog in planes integer overwrite graph fit net placement blocks identity nochart; do
    clang++ -O3 -std=c++17 -ffp-contract=off "$d/$prog.cpp" -o "$g/$prog"
done
cp "$g/integer" "$g/coarse"
python3 -B "$d/screen525.py"
for p in planes coarse integer; do python3 -B "$d/geometry.py" "$p"; done
for p in flanks sample joint names transfer; do python3 -B "$d/$p.py"; done
"$g/graph" EN >"$r/graph.log"
"$g/graph" FI >"$r/graphFI.log"
for lang in EN FI; do
    "$g/fit" "$lang"
    python3 -B "$d/evaluate.py" "$lang"
done
for p in returns simulate netdata; do python3 -B "$d/$p.py"; done
for lang in EN FI; do
    "$g/net" "$lang" >"$r/net$lang.log"
    python3 -B "$d/netgrade.py" "$lang"
done
python3 -B "$d/placement.py" inputs
"$g/placement" >"$r/placement.log"
python3 -B "$d/placement.py" analyze
python3 -B "$d/verify.py"
python3 -B "$d/definitions.py"
for lang in EN FI; do
    python3 -B "$d/direct.py" "$lang"
    "$g/net" "$lang" direct >"$r/direct$lang.log"
done
python3 -B "$d/directgrade.py"
python3 -B "$d/blocks.py"
"$g/blocks" >"$r/blocks.log"
python3 -B "$d/blocktest.py"
python3 -B "$d/dual.py"
python3 -B "$d/identity.py" inputs
"$g/identity" >"$r/identity.log"
python3 -B "$d/identity.py" evaluate
python3 -B "$d/menus.py"
"$g/nochart" >"$r/nochart.log"
python3 -B "$d/receipt.py"
