#!/bin/sh
# From the repository root. Runs sequentially. No package installation.
set -eu
S=scripts/work/W618
D=generated/work_W618
if [ "${W618_BOUNDARY:-W372}" != W532 ]; then D="$D/w372"; fi
mkdir -p "$D" results/work/W618/w532
export TMPDIR="$PWD/$D" PYTHONDONTWRITEBYTECODE=1
for p in scan replay relax switch rotate recheck merge mergecheck distance split splitcheck refine; do
    clang++ -std=c++17 -O3 "$S/$p.cpp" -o "$D/$p"
done
clang++ -std=c++17 -O3 -DCHECK "$S/refine.cpp" -o "$D/verify"
python3 -B "$S/test.py"
python3 -B "$S/replay.py"
if [ "${W618_BOUNDARY:-W372}" != W532 ]; then python3 -B "$S/nullcheck.py"; fi
python3 -B "$S/relax.py"
for p in switch rotate recheck merge mergecheck distance split splitcheck; do
    "$D/$p" < "$D/cases" > "$D/$p.out"
done
for p in refine verify; do
    "$D/$p" "$D/splitcheck.out" < "$D/cases" > "$D/$p.out"
done
for p in bounds summarize rotation merged residual distance splits; do
    python3 -B "$S/$p.py"
done
clang++ -std=c++17 -O3 "$S/classes.cpp" -o "$D/classes"
clang++ -std=c++17 -O3 -DENUMERATE "$S/classes.cpp" -o "$D/enumerate"
clang++ -std=c++17 -O3 "$S/classgrid.cpp" -o "$D/classgrid"
clang++ -std=c++17 -O3 -DCHECK "$S/classgrid.cpp" -o "$D/gridverify"
for p in classes enumerate; do
    "$D/$p" < "$D/cases" > "$D/$p.out"
done
cmp "$D/classes.out" "$D/enumerate.out"
for p in classgrid gridverify; do
    "$D/$p" "$D/classes.out" < "$D/cases" > "$D/$p.out"
done
cmp "$D/classgrid.out" "$D/gridverify.out"
python3 -B "$S/classcounts.py"
clang++ -std=c++17 -O3 "$S/local.cpp" -o "$D/local"
clang++ -std=c++17 -O3 -DCHECK "$S/local.cpp" -o "$D/localcheck"
for p in local localcheck; do
    "$D/$p" "$D/classgrid.out" < "$D/cases" > "$D/$p.out"
done
for p in free freecheck; do
    clang++ -std=c++17 -O3 "$S/$p.cpp" -o "$D/$p"
    "$D/$p" < "$D/cases" > "$D/$p.out"
done
python3 -B "$S/finalchecks.py"
python3 -B "$S/manifest.py"
