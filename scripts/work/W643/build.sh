#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W643"
mkdir -p "$TMPDIR" results/work/W643
for name in "$@"; do
 clang++ -std=c++17 -Wall -Wextra -O3 scripts/work/W643/"$name".cpp -o "$TMPDIR/$name"
done
