#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W557"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O3 -Wall -Wextra "scripts/work/W557/$1.cpp" -o "$TMPDIR/$1"
