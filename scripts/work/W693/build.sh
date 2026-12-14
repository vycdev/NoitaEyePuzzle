#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W693"
mkdir -p "$TMPDIR" results/work/W693
for name in "$@"; do
    clang++ -std=c++17 -O3 -Wall -Wextra -fno-modules -o "$TMPDIR/$name" "scripts/work/W693/$name.cpp"
done
