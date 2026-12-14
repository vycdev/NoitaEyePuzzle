#!/bin/sh
set -eu
d=generated/work_W746
mkdir -p "$d"
export TMPDIR="$PWD/$d"
for r in 0 1; do
    clang++ -O3 -std=c++17 -Wall -Wextra -DREVERSE=$r -fmodules-cache-path="$TMPDIR/modules" scripts/work/W746/phase.cpp -o "$d/phase$r"
    clang++ -O3 -std=c++17 -Wall -Wextra -DREVERSE=$r -DJOINT -fmodules-cache-path="$TMPDIR/modules" scripts/work/W746/phase.cpp -o "$d/joint$r"
    clang++ -O3 -std=c++17 -Wall -Wextra -DREVERSE=$r -DSUFFIX -fmodules-cache-path="$TMPDIR/modules" scripts/work/W746/phase.cpp -o "$d/suffix$r"
done
