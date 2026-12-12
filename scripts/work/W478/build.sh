#!/bin/sh
set -eu
mkdir -p generated/work_W478
export TMPDIR="$PWD/generated/work_W478"
for name in "$@"; do
    /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O3 "scripts/work/W478/$name.cpp" -o "generated/work_W478/$name"
done
