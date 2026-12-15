#!/bin/sh
set -eu
d="$PWD/generated/work_W824"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic scripts/work/W802/phase.cpp -o "$d/phase"
