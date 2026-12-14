#!/bin/sh
set -eu
cd "$(dirname "$0")/../../.."
mkdir -p generated/work_W742 results/work/W742
export TMPDIR="$PWD/generated/work_W742"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
out="$TMPDIR"
extra=""
if [ "${1:-}" = "--checked" ]; then
    out="$TMPDIR/checked"
    mkdir -p "$out"
    extra="-fsanitize=undefined -fsanitize-trap=undefined"
fi
for name in screen free threshold spacing allocate loss affine bounds edits period patterns slices rotate; do
    c++ -std=c++17 -O3 -Wall -Wextra -pedantic $extra -shared -fPIC \
        "scripts/work/W742/$name.cpp" -o "$out/$name.so"
done
