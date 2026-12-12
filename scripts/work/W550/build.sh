#!/bin/sh
set -eu
mkdir -p generated/work_W550
export TMPDIR="$PWD/generated/work_W550"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
if [ -x /Library/Developer/CommandLineTools/usr/bin/clang++ ]; then
    set -- /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
else
    set -- "${CXX:-c++}"
fi
for name in halves direct; do
    "$@" -O3 -std=c++17 "scripts/work/W550/$name.cpp" -o "$TMPDIR/$name"
done
cp "$TMPDIR/halves" "$TMPDIR/bounded"
