#!/bin/sh
set -eu
D=generated/work_W596
mkdir -p "$D"
export TMPDIR="$PWD/$D" CLANG_MODULE_CACHE_PATH="$PWD/$D/cache"
CXX=clang++
if test -x /Library/Developer/CommandLineTools/usr/bin/clang++; then
    CXX=/Library/Developer/CommandLineTools/usr/bin/clang++
    export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
fi
"$CXX" -std=c++17 -Wall -O3 "scripts/work/W596/$1.cpp" -o "$D/$1"
