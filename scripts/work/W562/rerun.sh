#!/bin/sh
# Run from repository root. All outputs and temporary files are local.
set -eu
src=scripts/work/W562
bin=generated/work_W562
mkdir -p "$bin" results/work/W562
export TMPDIR="$PWD/$bin" PYTHONDONTWRITEBYTECODE=1
for prog in capacity confirm
do
    if test -x /Library/Developer/CommandLineTools/usr/bin/clang++
    then
        /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -fno-modules -O3 -std=c++17 "$src/$prog.cpp" -o "$bin/$prog"
    else
        "${CXX:-c++}" -std=c++17 -O3 "$src/$prog.cpp" -o "$bin/$prog"
    fi
done
for step in screen replay gaps join bounds permutation confirm capacity disjoint jumps
do
    date -u
    python3 -B "$src/$step.py"
done
