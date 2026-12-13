#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
s=scripts/work/W610
d=generated/work_W610
export TMPDIR="$PWD/$d"
clang++ -O3 -std=c++17 -Wall -Wextra "$s/boundary.cpp" -o "$d/boundary"
python3 "$s/boundary.py"
"$d/boundary"
