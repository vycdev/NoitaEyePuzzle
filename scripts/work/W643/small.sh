#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W643"
s=scripts/work/W643
clang++ -std=c++17 -O3 -DPRIME=7 "$s/pencil.cpp" -o "$TMPDIR/tiny"
for p in 3 5; do
 for name in alternate altback; do
   clang++ -std=c++17 -O3 -DPRIME="$p" "$s/$name.cpp" -o "$TMPDIR/$name$p"
 done
done
for name in trim trimback double; do
 clang++ -std=c++17 -O3 -DPRIME=5 "$s/$name.cpp" -o "$TMPDIR/${name}5"
done
for name in charts chartback mixed; do
 clang++ -std=c++17 -O3 -DPRIME=7 "$s/$name.cpp" -o "$TMPDIR/${name}7"
done
