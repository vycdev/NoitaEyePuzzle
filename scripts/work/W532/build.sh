#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W532"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 -Wall -Wextra "scripts/work/W532/$1.cpp" -o "$TMPDIR/$1"
