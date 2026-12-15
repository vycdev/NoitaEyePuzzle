#!/bin/sh
# From the repository root. Runs sequentially. Bulk files stay in generated.
set -eu
src=scripts/work/W791
export TMPDIR="$PWD/generated/work_W791"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR" results/work/W791
for program in literal support free local sparse joint panel hit path index extra match inject finite
do
    clang++ -O3 -std=c++17 -Wall -Wextra -fno-modules "$src/$program.cpp" -o "$TMPDIR/$program"
done
for program in check run support free touch local sparse joint panel hit path index extra match inject
do
    python3 -B "$src/$program.py"
done
"$TMPDIR/finite" > results/work/W791/finite.txt
python3 -B "$src/summary.py"
