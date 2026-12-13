#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W626"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
mkdir -p "$TMPDIR" results/work/W626
toolchain=/Library/Developer/CommandLineTools
for unit in "$@"; do
    "$toolchain/usr/bin/clang++" -isysroot "$toolchain/SDKs/MacOSX.sdk" \
        -std=c++17 -O3 -dynamiclib "scripts/work/W626/$unit.cpp" -o "$TMPDIR/$unit.dylib"
done
