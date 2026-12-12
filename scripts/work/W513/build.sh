set -eu
export TMPDIR="$PWD/generated/work_W513"
mkdir -p "$TMPDIR"
for name in "$@"; do
    /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 -fno-modules "scripts/work/W513/$name.cpp" -o "$TMPDIR/$name"
done
