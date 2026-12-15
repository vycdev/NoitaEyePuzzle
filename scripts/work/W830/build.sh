#!/bin/sh
set -eu
mkdir -p generated/work_W830 results/work/W830
export TMPDIR="$PWD/generated/work_W830"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/clang-cache"
for source in "${@:-screen}"; do
    clang++ -std=c++17 -Wall -Wextra -O3 -fPIC -shared "scripts/work/W830/$source.cpp" -o "$TMPDIR/$source.dylib"
done
