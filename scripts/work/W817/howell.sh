#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W817"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/clang-cache"
c++ -std=c++17 -Wall -Wextra -pedantic -O3 -fPIC -shared scripts/work/W817/howell.cpp -o "$TMPDIR/howell.dylib"
