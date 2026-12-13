#!/bin/sh
# Run from the research repository root. No dependency installation.
set -eu
src=scripts/work/W617
export TMPDIR="$PWD/generated/work_W617"
mkdir -p "$TMPDIR" results/work/W617
export PYTHONDONTWRITEBYTECODE=1
for prog in repair phase variable consistent common expand windows edits rankdamage checkdamage
do
    clang++ -O3 -std=c++17 "$src/$prog.cpp" -o "$TMPDIR/$prog"
done
cp "$TMPDIR/expand" "$TMPDIR/expand_part"
for prog in marker recount sync inventory numbering repair attribution schedules nonlinear robust phase variable
do
    python3 -B "$src/$prog.py"
done
python3 -B "$src/variable.py" --consistent
for prog in common exceptions verify expand partitions windows edits drop rankdamage checkdamage audit
do
    python3 -B "$src/$prog.py"
done
python3 -B "$src/windows.py" --strict
