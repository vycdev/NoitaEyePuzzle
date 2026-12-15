#!/bin/sh
# From the repository root on macOS: sh scripts/work/W814/run.sh
# Leave asserts enabled. No other work item's outputs are created.
set -eu
export PYTHONDONTWRITEBYTECODE=1
work=scripts/work/W814
export TMPDIR="$PWD/generated/work_W814"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
mkdir -p "$TMPDIR" results/work/W814
for src in literal visit reach panel multiple condition minimum stride affine sparse replay
do
    name="$src"
    if [ "$src" = replay ]; then name=independent; fi
    clang++ -O3 -Wall -Wextra -std=c++17 -dynamiclib "$work/$src.cpp" -o "$TMPDIR/$name.dylib"
done
clang++ -DLONG_PREFIX -O3 -Wall -Wextra -std=c++17 -dynamiclib "$work/minimum.cpp" -o "$TMPDIR/long.dylib"
if [ "${1-}" = build ]; then exit 0; fi
for job in tiny practice decision814 literal814 reach condition panel multiple refine universal entry minimum shortest proof lower stride affine sparse replay verify
do
    python3 -B "$work/$job.py"
done
