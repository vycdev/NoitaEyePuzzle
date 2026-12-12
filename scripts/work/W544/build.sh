#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W544"
mkdir -p "$TMPDIR"
if [ -d /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk ]; then
    export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
    CXX=/Library/Developer/CommandLineTools/usr/bin/clang++
fi
for name in "$@"; do
    "${CXX:-c++}" -std=c++17 -O3 "scripts/work/W544/$name.cpp" -o "$TMPDIR/$name"
    if [ "$name" = roles ] || [ "$name" = deficit ] || [ "$name" = optional ]; then
        python3 -B "scripts/work/W544/$name.py"
    else
        python3 -B scripts/work/W544/pool.py "$name"
    fi
done
