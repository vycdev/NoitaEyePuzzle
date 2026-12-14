#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W728"
mkdir -p "$TMPDIR" results/work/W728
for file in edge_audit icc_partition freespace freespace_check project offsets replay_offsets origins reverse
do
    clang++ -O3 -std=c++17 -fno-modules "scripts/work/W728/$file.cpp" -o "$TMPDIR/$file"
done
for file in origins reverse
do
    clang++ -O3 -std=c++17 -fno-modules -DSPACING "scripts/work/W728/$file.cpp" -o "$TMPDIR/${file}_space"
done
for file in origins reverse
do
    clang++ -O3 -std=c++17 -fno-modules -DSPACING -DCOINCIDENCE "scripts/work/W728/$file.cpp" -o "$TMPDIR/${file}_icc"
done
