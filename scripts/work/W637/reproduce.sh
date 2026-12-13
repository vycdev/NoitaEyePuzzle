#!/bin/bash
# Run from the repository root. No staging, external fetch or dependency install.
set -euo pipefail
s=scripts/work/W637
b=generated/work_W637
mkdir -p "$b" results/work/W637
export TMPDIR="$PWD/$b" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for f in gap packed_check words omit verify_omit; do
    clang++ -O3 -std=c++17 "$s/$f.cpp" -o "$b/$f"
done
for f in screen replay refine spread gap check_gap packed packed_check book anchor words; do
    python3 -B "$s/$f.py"
done
python3 -B "$s/words.py" verify
for f in metrics erasure check_erase diversity check_diversity contexts quotes omit audit; do
    python3 -B "$s/$f.py"
done
for arm in condition scramble; do
    python3 -B "$s/condition.py" "$arm"
done
for arm in deletionM deletionText; do
    python3 -B "$s/omit_null.py" "$arm"
    python3 -B "$s/omit_null.py" "$arm" verify
done
python3 -B "$s/verify.py"
