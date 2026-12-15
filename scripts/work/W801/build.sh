#!/bin/sh
set -eu
gen="$PWD/generated/work_W801"
mkdir -p "$gen" results/work/W801
export TMPDIR="$gen" CLANG_MODULE_CACHE_PATH="$gen/modules"
for prog in "$@"; do
  clang++ -O3 -std=c++17 -Wall -Wextra "scripts/work/W801/$prog.cpp" -o "$gen/$prog"
done
