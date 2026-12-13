#!/bin/bash
# Run from the repository root, Apple arm64 Clang and Python 3.9.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
s=scripts/work/W610
for job in run calibrate boundary extra align conditional memo partial; do
    bash "$s/$job.sh"
done
python3 "$s/crop.py"
python3 "$s/report.py"
