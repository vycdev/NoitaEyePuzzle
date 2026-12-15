#!/bin/sh
set -eu
d="$PWD/generated/work_W796"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
for tool in "$@"; do
    clang++ -O3 -std=c++17 -Wall -Wextra -pedantic "scripts/work/W796/$tool.cpp" -o "$d/$tool"
done
