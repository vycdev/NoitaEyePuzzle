set -eu
export TMPDIR="$PWD/generated/work_W607"
mkdir -p "$TMPDIR/cache"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -Wall -Wextra -O3 -std=c++17 "scripts/work/W607/$1.cpp" -o "$TMPDIR/$1"
