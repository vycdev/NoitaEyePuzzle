set -eu
export TMPDIR="$PWD/generated/work_W479"
mkdir -p "$TMPDIR" results/work/W479
for src in link replay cv tilt split invariant cycle; do
  clang++ -O3 -std=c++17 -dynamiclib scripts/work/W479/$src.cpp -o "$TMPDIR/$src.dylib"
done
