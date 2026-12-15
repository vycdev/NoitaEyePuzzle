#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W822"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/clang"
mkdir -p "$TMPDIR"
for target in "$@"
do
    clang++ -std=c++17 -Wall -Wextra -O3 "scripts/work/W822/$target.cpp" -o "$TMPDIR/$target"
done
