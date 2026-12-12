set -eu
export TMPDIR="$PWD/generated/work_W559"
mkdir -p "$TMPDIR/cache"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O3 scripts/work/W559/tree.cpp -o "$TMPDIR/tree"
