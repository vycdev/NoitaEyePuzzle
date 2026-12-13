#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
s=scripts/work/W610
d=generated/work_W610
mkdir -p "$d" results/work/W610
export TMPDIR="$PWD/$d"
clang++ -O3 -std=c++17 -Wall -Wextra "$s/scan.cpp" -o "$d/scan"
python3 "$s/prepare610.py"
python3 "$s/prepare610.py" line | "$d/scan"
python3 "$s/audit.py"
for a in distance drift capacity path; do
    clang++ -O3 -std=c++17 -Wall -Wextra "$s/$a.cpp" -o "$d/$a"
    "$d/$a"
done
