#!/bin/sh
# From the repository root.
set -eu
d=scripts/work/W660
mkdir -p generated/work_W660 results/work/W660
export TMPDIR="$PWD/generated/work_W660"
for target in erasure wildcheck contexts sepcheck verses links; do
  clang++ -O3 -std=c++17 "$d/$target.cpp" -o "$TMPDIR/$target"
done
for step in source scan replay anchor capacity spaced split alliv erasure copied replace wildcheck context lexicon surrogates rivals divergence separators sepcheck versecheck links linkcheck quota quotacheck plantall aliases verify; do
  python3 -B "$d/$step.py"
done
for target in erasure wildcheck contexts sepcheck verses links; do
  unlink "$TMPDIR/$target"
done
