#!/bin/bash
# From the repository root. Needs Python with NumPy, and clang++ with C++17.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export TMPDIR="$PWD/generated/work_W694"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/clang"
mkdir -p "$TMPDIR" results/work/W694
src=scripts/work/W694
py=${PYTHON:-$HOME/eyeloop/venv/bin/python}
date -u
for job in forks replay attain; do "$py" -B "$src/$job.py"; done
for job in power conditional relax deal; do
    clang++ -O3 -Wall -Wextra -std=c++17 -fno-modules "$src/$job.cpp" -o "$TMPDIR/$job"
done
"$py" -B "$src/power.py" 0 4096
for job in conditional triples relax background expect deal; do
    "$py" -B "$src/$job.py"
done
date -u
