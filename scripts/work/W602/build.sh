#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W602"
mkdir -p "$TMPDIR" results/work/W602
toolchain=/Library/Developer/CommandLineTools
for unit in qualify replay trim skip variable skipcheck any anycheck partial near nearcheck; do
    target=$unit
    if [ "$unit" = skip ]; then target=skip2; fi
    "$toolchain/usr/bin/clang++" -isysroot "$toolchain/SDKs/MacOSX.sdk" \
        -std=c++17 -O3 -dynamiclib "scripts/work/W602/$unit.cpp" -o "$TMPDIR/$target.dylib"
done
