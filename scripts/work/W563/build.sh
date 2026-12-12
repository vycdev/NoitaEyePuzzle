#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W563"
mkdir -p "$TMPDIR" results/work/W563
for name in "$@"; do
    /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O3 -dynamiclib scripts/work/W563/"$name".cpp -o "$TMPDIR"/"$name".dylib
done
