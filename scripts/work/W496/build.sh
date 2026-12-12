#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W496"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
mkdir -p "$TMPDIR"
if [ -d /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk ]; then
    export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
    CXX=/Library/Developer/CommandLineTools/usr/bin/clang++
fi
for x in replay nulls single four union; do
    "${CXX:-c++}" -std=c++17 -O3 scripts/work/W496/$x.cpp -o "$TMPDIR/$x"
done
"${CXX:-c++}" -std=c++17 -O3 -DEXACT scripts/work/W496/union.cpp -o "$TMPDIR/exact"
"${CXX:-c++}" -std=c++17 -O3 -DEXACT -DFOURTEEN scripts/work/W496/union.cpp -o "$TMPDIR/fourteen"
