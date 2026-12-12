set -eu
export TMPDIR="$PWD/generated/work_W547"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
clang++ -O3 -std=c++17 scripts/work/W547/"$1".cpp -o "$TMPDIR/$1"
