#!/bin/sh
set -eu
mkdir -p generated/work_W820 results/work/W820
export TMPDIR="$PWD/generated/work_W820" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W820/modules"
for prog in "$@"; do
    clang++ -O3 -std=c++17 -Wall -Wextra "scripts/work/W820/$prog.cpp" -o "generated/work_W820/$prog"
done
