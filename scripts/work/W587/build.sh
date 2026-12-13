#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W587"
mkdir -p "$TMPDIR" results/work/W587
for module in "$@"; do
  /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -Wall -Wextra -O3 -dynamiclib scripts/work/W587/"$module".cpp -o "$TMPDIR"/"$module".dylib
done
