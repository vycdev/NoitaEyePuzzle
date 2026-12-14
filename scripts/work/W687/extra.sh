#!/bin/sh
set -eu
cd "$(dirname "$0")/../../.."
export TMPDIR="$PWD/generated/work_W687"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
c++ -std=c++17 -O3 -fPIC -shared scripts/work/W687/batch.cpp -o "$TMPDIR/fast.so"
c++ -std=c++17 -O3 -fPIC -shared scripts/work/W687/extra.cpp -o "$TMPDIR/extra.so"
