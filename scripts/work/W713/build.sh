#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W713"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/clang"
mkdir -p "$CLANG_MODULE_CACHE_PATH"
clang++ -O3 -std=c++17 -dynamiclib scripts/work/W713/minors.cpp -o "$TMPDIR/minors.dylib"
clang++ -O3 -std=c++17 -dynamiclib scripts/work/W713/logic.cpp -o "$TMPDIR/logic.dylib"
clang++ -O3 -std=c++17 -dynamiclib scripts/work/W713/selector.cpp -o "$TMPDIR/selector.dylib"
clang++ -O3 -std=c++17 -dynamiclib scripts/work/W713/feature.cpp -o "$TMPDIR/feature.dylib"
clang++ -O3 -std=c++17 -dynamiclib scripts/work/W713/partition.cpp -o "$TMPDIR/partition.dylib"
clang++ -O3 -std=c++17 -dynamiclib scripts/work/W713/partition_fast.cpp -o "$TMPDIR/fast.dylib"
clang++ -O3 -std=c++17 -dynamiclib scripts/work/W713/compare.cpp -o "$TMPDIR/compare.dylib"
