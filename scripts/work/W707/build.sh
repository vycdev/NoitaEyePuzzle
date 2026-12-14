#!/bin/sh
set -eu
d="$PWD/generated/work_W707"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
for prog in "$@"; do
  clang++ -std=c++17 -O3 -Wall -Wextra "scripts/work/W707/$prog.cpp" -o "$d/$prog"
done
