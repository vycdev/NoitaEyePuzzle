set -eu
export TMPDIR="$PWD/generated/work_W573"
mkdir -p "$TMPDIR"
base=/Library/Developer/CommandLineTools
if [ -x "$base/usr/bin/clang++" ] && [ -d "$base/SDKs/MacOSX.sdk" ]; then
    "$base/usr/bin/clang++" -isysroot "$base/SDKs/MacOSX.sdk" -O3 -std=c++17 -Wall "scripts/work/W573/$1.cpp" -o "$TMPDIR/$1"
else
    c++ -O3 -std=c++17 -Wall "scripts/work/W573/$1.cpp" -o "$TMPDIR/$1"
fi
