#!/bin/sh
set -eu
mkdir -p generated/work_W817 results/work/W817
export TMPDIR="$PWD/generated/work_W817"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/clang-cache"
c++ -std=c++17 -Wall -Wextra -pedantic -O3 -fPIC -shared scripts/work/W817/block.cpp -o "$TMPDIR/filter.dylib"
c++ -std=c++17 -Wall -Wextra -pedantic -O3 -fPIC -shared scripts/work/W817/orbit.cpp -o "$TMPDIR/orbit.dylib"
c++ -std=c++17 -Wall -Wextra -pedantic -O3 -fPIC -shared scripts/work/W817/dense.cpp -o "$TMPDIR/dense.dylib"
