#!/bin/sh
set -eu
mkdir -p generated/work_W659 results/work/W659
export TMPDIR="$PWD/generated/work_W659"
for unit in pairs replay; do
  clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W619/$unit.cpp -o "$TMPDIR/$unit.so"
done
clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W659/sign.cpp -o "$TMPDIR/sign.so"
clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W635/recount.cpp -o "$TMPDIR/recount.so"
clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W659/pooled.cpp -o "$TMPDIR/pooled.so"
