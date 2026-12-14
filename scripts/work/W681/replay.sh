#!/bin/bash
# Run from the repository root, with the Python environment used for W681.
set -euo pipefail
PY=${PYTHON:-"$HOME/eyeloop/venv/bin/python"}
work=scripts/work/W681
bulk=generated/work_W681
mkdir -p "$bulk" results/work/W681
printf '*\n' > "$bulk/.gitignore"
export TMPDIR="$PWD/$bulk" CLANG_MODULE_CACHE_PATH="$PWD/$bulk/modules"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
date -u
for job in screen audit expanded imports tables; do
    "$PY" -B "$work/$job.py"
done
for job in retry cycle sliding; do
    clang++ -O3 -std=c++17 -Wall -Wextra "$work/$job.cpp" -o "$bulk/$job"
done
for job in retry_forward retry_inverse union; do
    "$PY" -B "$work/$job.py"
done
"$PY" -B "$work/cycle.py" tiny
"$PY" -B "$work/cycle.py" 0 &
first=$!
"$PY" -B "$work/cycle.py" 1 &
second=$!
wait "$first"
wait "$second"
"$PY" -B "$work/cycle.py" combine
"$PY" -B "$work/trace.py"
"$PY" -B "$work/witness.py"
"$PY" -B "$work/held.py"
"$PY" -B "$work/sliding.py" tiny
"$PY" -B "$work/sliding.py" 0 &
first=$!
"$PY" -B "$work/sliding.py" 1 &
second=$!
wait "$first"
wait "$second"
"$PY" -B "$work/sliding.py" compare
"$PY" -B "$work/rounding.py"
"$PY" -B "$work/intervals.py"
"$PY" -B "$work/equal_width.py"
"$PY" -B "$work/check.py"
date -u
