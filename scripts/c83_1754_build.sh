#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."
work=generated/copy83_1754
mkdir -p "$work/bin" "$work/tmp"
printf '*\n' > "$work/.gitignore"
export TMPDIR="$PWD/$work/tmp"
export CLANG_MODULE_CACHE_PATH="$TMPDIR"
clang -O2 -Wall -Wextra -Werror scripts/c83_1754_footprint.c -o "$work/bin/footprint"
clang -O2 -dynamiclib -DSH1723_LIBRARY scripts/c83_1754_footprint.c -o "$work/bin/footprint.dylib"
clang++ -std=c++17 -O2 -dynamiclib scripts/c83_1754_deadline.cpp -o "$work/bin/deadline.dylib"
