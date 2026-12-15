#!/bin/sh
# Run from the repository root. Build products only in the ignored job directory.
set -eu
S=scripts/work/W809
G=generated/work_W809
mkdir -p "$G" results/work/W809
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/cache"
compile_w809() {
    output=$1
    source=$2
    shift 2
    clang++ -std=c++17 -O3 -Wall -Wextra "$@" "$S/$source.cpp" -o "$G/$output"
}
compile_w809 word word
compile_w809 long long
compile_w809 deep long -DDEEP
compile_w809 whole long -DDEEP -DWHOLE
compile_w809 blocks blocks
compile_w809 bands long -DBANDS
compile_w809 partner long -DBANDS -DWHOLE -DPARTNER
compile_w809 catalog word -DGROUPS
compile_w809 priority word -DPRIORITY
compile_w809 reverse word -DPRIORITY -DGROUPS
compile_w809 sparse word -DPRIORITY -DGROUPS -DSPARSE
compile_w809 bigword word -DALL_SIZES
compile_w809 alphabet long -DALL_SIZES -DWHOLE
compile_w809 pairs pairs
compile_w809 between long -DWHOLE -DPARTNER
