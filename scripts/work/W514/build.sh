#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W514"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
mkdir -p "$TMPDIR" results/work/W514
export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
for file in scripts/work/W496/replay.cpp scripts/work/W514/*.cpp; do
    /Library/Developer/CommandLineTools/usr/bin/clang++ -std=c++17 -O3 "$file" -o "$TMPDIR/$(basename "$file" .cpp)"
done
