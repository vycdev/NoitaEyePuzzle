#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W612"
mkdir -p "$TMPDIR"
compiler=/Library/Developer/CommandLineTools/usr/bin/clang++
build612() {
  "$compiler" -std=c++17 -O3 -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -fmodules-cache-path="$TMPDIR/cache" "$@"
}
build612 scripts/work/W595/menu.cpp -o "$TMPDIR/menu"
build612 -dynamiclib scripts/work/W612/pricer.cpp -o "$TMPDIR/pricer.dylib"
build612 scripts/work/W612/exact.cpp -o "$TMPDIR/exact"
build612 scripts/work/W595/ranks.cpp -o "$TMPDIR/ranks"
