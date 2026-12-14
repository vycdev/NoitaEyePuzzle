#!/bin/sh
# Rebuild development diagnostics only in a clean checkout without receipts.
# The separate gate is never drawn by this script.
set -eu
src=scripts/work/W662
out=results/work/W662
export TMPDIR="$PWD/generated/work_W662"
mkdir -p "$TMPDIR" "$out"
if test -e "$out/development.json" || test -e "$out/freeze.json"; then
    echo "Preserving existing results. Use gate.py verify for gate receipts." >&2
    exit 1
fi
clt=/Library/Developer/CommandLineTools
compile() {
    "$clt/usr/bin/clang++" -isysroot "$clt/SDKs/MacOSX.sdk" -std=c++17 -O3 \
        -fmodules-cache-path="$TMPDIR/cache" "$@"
}
for name in worst propagate fragment fragment_back nearest nearest_back interior open open_back converse; do
    compile "$src/$name.cpp" -o "$TMPDIR/$name"
done
for name in open open_back; do
    compile -DREDUCED "$src/$name.cpp" -o "$TMPDIR/reduced_$name"
done
python3 -B "$src/develop.py"
python3 -B "$src/gate.py" rehearse
"$TMPDIR/propagate" > "$TMPDIR/costs"
for name in aliases trails worst propagate ablate fragment nearest segments interior; do
    python3 -B "$src/$name.py"
done
for name in open open_back reduced_open reduced_open_back; do
    python3 -B "$src/openscan.py" "$name"
done
for name in opentest price initials; do
    python3 -B "$src/$name.py"
done
python3 -B "$src/images.py"
python3 -B "$src/compare.py" forward
python3 -B "$src/compare.py" backward
python3 -B "$src/compare.py"
