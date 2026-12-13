#!/bin/sh
set -eu
mkdir -p generated/work_W635 results/work/W635
export TMPDIR="$PWD/generated/work_W635"
for unit in pairs replay; do
  clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W619/$unit.cpp -o "$TMPDIR/$unit.so"
done
clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W635/recount.cpp -o "$TMPDIR/recount.so"
