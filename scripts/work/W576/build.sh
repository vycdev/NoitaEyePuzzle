#!/bin/sh
set -eu
name=${1:-count}
mkdir -p generated/work_W576
export TMPDIR="$PWD/generated/work_W576"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
if [ -x /Library/Developer/CommandLineTools/usr/bin/clang++ ]; then
    set -- /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
else
    set -- "${CXX:-c++}"
fi
"$@" -O3 -std=c++17 scripts/work/W576/"$name".cpp -o "$TMPDIR/$name"
