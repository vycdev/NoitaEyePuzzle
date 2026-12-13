#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W585"
mkdir -p "$TMPDIR"
base=/Library/Developer/CommandLineTools
for name in "$@"; do
  "$base/usr/bin/clang++" -std=c++17 -O3 -isysroot "$base/SDKs/MacOSX.sdk" \
      -fno-modules "scripts/work/W585/$name.cpp" -o "$TMPDIR/$name"
done
