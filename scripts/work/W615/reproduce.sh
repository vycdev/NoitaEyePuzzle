#!/bin/sh
# From the repository root. Runs sequentially. Results include elapsed seconds.
set -eu
src=scripts/work/W615
export TMPDIR="$PWD/generated/work_W615"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
mkdir -p "$TMPDIR" results/work/W615
for exe in omit_check middle threshold project bridge spacers defect dropnull; do
    clang++ -O3 -std=c++17 "$src/$exe.cpp" -o "$TMPDIR/$exe"
done
for base in crib replay insertions seam check robust words cross short conditional anagrams omit omit_check halves strict middle; do
    python3 -B "$src/$base.py"
done
for arm in audit N text; do
    python3 -B "$src/threshold.py" "$arm"
done
for base in erase project bridge restore spacers certificate; do
    python3 -B "$src/$base.py"
done
python3 -B "$src/defect.py" index
python3 -B "$src/defect.py" tuple
for arm in audit N text; do
    python3 -B "$src/dropnull.py" "$arm"
done
python3 -B "$src/verify.py"
