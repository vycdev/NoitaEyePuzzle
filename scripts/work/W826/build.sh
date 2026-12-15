#!/bin/sh
set -eu
g="$PWD/generated/work_W826"
mkdir -p "$g"
export TMPDIR="$g" CLANG_MODULE_CACHE_PATH="$g/modules"
for prog in "$@"; do
    clang++ -O3 -std=c++17 -Wall -Wextra "scripts/work/W826/$prog.cpp" -o "$g/$prog"
done
