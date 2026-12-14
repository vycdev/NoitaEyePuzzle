#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W700" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W700/cache"
mkdir -p "$CLANG_MODULE_CACHE_PATH"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic scripts/work/W700/"$1".cpp -o generated/work_W700/"$1"
