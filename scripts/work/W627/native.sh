#!/bin/sh
# From the repository root. See WORK_W627.md for inputs and run order.
set -eu
d=generated/work_W627
s=scripts/work/W627
r=results/work/W627
mkdir -p "$d" "$r"
export TMPDIR="$PWD/$d"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
name=${1:?expected a native check name}
source=$name
option=
case "$name" in
    capacity) python3 -B "$s/packets.py" ;;
    punct) source=capacity; option=-DPUNCT ;;
    affine|budget|fixed|local|local_check|mixed|order|order_check|path|power|project|tiny|triples|universal|verse_check) ;;
    *) echo "Unknown check $name" >&2; exit 1 ;;
esac
clang++ $option -O3 -std=c++17 "$s/$source.cpp" -o "$d/$name"
case "$name" in
    power) python3 -B "$s/power.py" ;;
    tiny) "$d/tiny" ;;
    verse_check) "$d/$name" < "$d/verse.txt" ;;
    triples) "$d/$name" < "$d/verse.txt" > "$r/$name.txt" ;;
    fixed|path|local_check|order_check|universal) "$d/$name" < "$d/in.txt" ;;
    *) "$d/$name" < "$d/in.txt" > "$r/$name.txt" ;;
esac
