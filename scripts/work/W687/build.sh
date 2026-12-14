#!/bin/sh
set -eu
cd "$(dirname "$0")/../../.."
export TMPDIR="$PWD/generated/work_W687"
mkdir -p "$TMPDIR" results/work/W687
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
# Select the existing portable nth_element implementation, including on ARM.
# The vector path cannot stop when fewer than 27 bins are nonempty.
sed 's/^#if defined(__aarch64__)$/#if 0/' scripts/kf2088_score.cpp |
    c++ -std=c++17 -O3 -fPIC -shared -include functional -x c++ - \
        scripts/work/W687/replay.cpp -o "$TMPDIR/portable.so"
