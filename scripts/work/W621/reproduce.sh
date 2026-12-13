#!/bin/sh
# From the repository root. No package installation or network use.
set -eu
src=scripts/work/W621
gen=generated/work_W621
mkdir -p "$gen" results/work/W621
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/$gen"
for unit in lines cross audit_skip null paths masks short_check transfer borders border_join
do
    clang++ -O3 -std=c++17 "$src/$unit.cpp" -o "$gen/$unit"
done
clang++ -O3 -std=c++17 -DPLANT "$src/border_join.cpp" -o "$gen/border_plant"
for unit in link replay tile lines check_lines skip exact audit_skip bisect_gap
do
    python3 -B "$src/$unit.py"
done
python3 -B "$src/null.py" N text order
for unit in check_null paths masks shorten short_check transfer cert
do
    python3 -B "$src/$unit.py"
done
python3 -B "$src/join.py" divide
python3 -B "$src/join.py" packed
python3 -B "$src/test_borders.py"
python3 -B "$src/verify.py"
