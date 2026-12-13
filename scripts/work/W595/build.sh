#!/bin/sh
# Run from the repository root. Keep binaries and scratch files out of results.
set -eu
export TMPDIR="$PWD/generated/work_W595"
mkdir -p "$TMPDIR" results/work/W595
if [ -x /Library/Developer/CommandLineTools/usr/bin/clang++ ]; then
    set -- /Library/Developer/CommandLineTools/usr/bin/clang++ \
        -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk \
        -fmodules-cache-path="$TMPDIR/cache"
else
    set -- "${CXX:-c++}"
fi
for name in menu ranks pack shared replay_shared shape pareto group obstructions; do
    "$@" -std=c++17 -O3 "scripts/work/W595/$name.cpp" -o "$TMPDIR/$name"
done
