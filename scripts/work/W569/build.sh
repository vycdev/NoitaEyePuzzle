set -eu
mkdir -p generated/work_W569
export TMPDIR="$PWD/generated/work_W569"
export CLANG_MODULE_CACHE_PATH="$TMPDIR"
compile() {
    /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -I"$TMPDIR" -std=c++17 -Wall -Wextra -O3 "$1" -o "$TMPDIR/$2"
}
compile scripts/work/W556/panels.cpp panels
compile scripts/work/W569/edges.cpp edges
compile scripts/work/W569/skip.cpp skip
compile scripts/work/W569/order.cpp order
compile scripts/work/W569/stream.cpp stream
compile scripts/work/W569/right.cpp right
compile scripts/work/W569/bounds.cpp bounds
compile scripts/work/W569/dag.cpp dag
compile scripts/work/W569/core.cpp core
compile scripts/work/W556/subseq.cpp subseq
compile scripts/work/W569/interval.cpp interval
compile scripts/work/W556/bands.cpp bands
compile scripts/work/W569/bitreach.cpp bitreach
compile scripts/work/W569/noun.cpp noun
sed '/^int main()/,$d' scripts/work/W556/bands.cpp > "$TMPDIR/bands.hpp"
compile scripts/work/W569/cross.cpp cross
