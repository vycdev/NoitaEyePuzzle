#!/bin/sh
set -eu
d="$PWD/generated/work_W777"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
for unit in "$@"; do
    clang++ -O3 -std=c++17 -Wall -Wextra -pedantic "scripts/work/W777/$unit.cpp" -o "$d/$unit"
done
