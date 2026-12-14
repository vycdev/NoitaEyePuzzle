#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W740"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
clang++ -O3 -std=c++17 -Wall -Wextra "scripts/work/W740/$1.cpp" -o "$TMPDIR/${2:-$1}"
