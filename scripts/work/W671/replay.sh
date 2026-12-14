#!/bin/bash
# From the repository root. Runs sequentially. Original window jobs ran concurrently.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export TMPDIR="$PWD/generated/work_W671" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W671/clang"
src=scripts/work/W671
out=results/work/W671
py=${PYTHON:-$HOME/eyeloop/venv/bin/python}
mkdir -p "$TMPDIR" "$out"
fetch_text() {
    if [[ ! -f "$TMPDIR/$1" ]]; then
        curl -fsSL --max-filesize 100000 "$2" -o "$TMPDIR/$1"
    fi
}
fetch_text nolla_prng.mjs https://raw.githubusercontent.com/Lymm37/noita-telescope/9e8b8a085649115630225b1b74563f91a53c02b4/js/nolla_prng.js
fetch_text map.txt https://gitlab.com/realgonzogames/lymms-binoculars/-/raw/96e233eccdb6738485cd17f0f7ad6a498501643d/lymmsbinoculars.py
lua=https://raw.githubusercontent.com/vexx32/noita-data/7b6eca945caa3f2fad7f759142cdd44033d80e5b/scripts
fetch_text perk.lua "$lua/perks/perk.lua"
fetch_text gun.lua "$lua/gun/gun.lua"
fetch_text utilities.lua "$lua/lib/utilities.lua"
# Only nolla_prng.mjs (reviewed, hash-checked before import) is run.
# The optional mutable post metadata was read separately and has no test role.
date -u
"$py" "$src/count.py"
clang++ -O3 -std=c++17 "$src/independent.cpp" -o "$TMPDIR/independent"
"$py" -c 'import sys; sys.path.insert(0,"scripts/work/W671");import count; [print(*v) for v in count.targets().values()]' |
    "$TMPDIR/independent" > "$out/independent.txt"
"$py" "$src/provenance.py"
"$py" "$src/adapters.py"
"$py" "$src/rounding.py"
"$py" "$src/placement.py"
"$py" "$src/controls.py"
clang++ -O3 -std=c++17 "$src/windows.cpp" -o "$TMPDIR/windows"
for a in 16807 48271; do
    "$TMPDIR/windows" "$a" 1 2147483647 > "$out/windows$a.txt"
done
"$py" "$src/check.py"
date -u
