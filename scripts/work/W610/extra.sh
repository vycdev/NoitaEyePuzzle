#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
s=scripts/work/W610
d=generated/work_W610
export TMPDIR="$PWD/$d"
python3 -c 'import json;print(json.load(open("results/work/W610/inputs.json"))["head"])' > "$d/head"
for a in stress units; do
    clang++ -O3 -std=c++17 -Wall -Wextra "$s/$a.cpp" -o "$d/$a"
    "$d/$a"
done
