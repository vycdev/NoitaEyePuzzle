#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W622"
mkdir -p "$TMPDIR" results/work/W622
for name in "$@"; do
  clang++ -std=c++17 -O3 -Wall -Wextra "scripts/work/W622/$name.cpp" -o "$TMPDIR/$name"
done
