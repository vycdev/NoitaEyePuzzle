#!/bin/sh
# From repository root. Set all temporary and compiler paths under ignored output.
set -eu
export TMPDIR="$PWD/generated/work_W655"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
case "$1" in
direct) flag=-DDIRECT ;;
corrected) flag= ;;
*) exit 1 ;;
esac
for src in probe windows; do
    clang++ -O3 -std=c++17 $flag scripts/work/W655/$src.cpp -o "$TMPDIR/$src-$1"
done
cd "$TMPDIR"
"./probe-$1" > "probe_$1"
"./windows-$1" < input > "$1" 2> "cpu_$1"
