set -eu
export TMPDIR="$PWD/generated/work_W653"
mkdir -p "$TMPDIR"
for name in "$@"; do
  clang++ -std=c++17 -Wall -O3 -fno-modules scripts/work/W653/$name.cpp -o "$TMPDIR/$name"
done
