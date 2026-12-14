#!/bin/sh
set -eu
gen="$PWD/generated/work_W723"
mkdir -p "$gen" results/work/W723
export TMPDIR="$gen" CLANG_MODULE_CACHE_PATH="$gen/modules"
set -- -O3 -std=c++17 -Wall -Wextra
if [ "${W723_TRAPS:-0}" = 1 ]; then
    set -- "$@" -fsanitize=undefined -fsanitize-trap=undefined
fi
for unit in W723/scan W723/window W723/delays W683/bags W683/sharedbags \
            W723/weighted W723/short W723/types W723/blocks W723/audit \
            W723/diagram W723/omit W723/rolling W723/hidden; do
    clang++ "$@" "scripts/work/$unit.cpp" -o "$gen/${unit#*/}"
done
