#!/bin/bash
set -euo pipefail
s=scripts/work/W610
d=generated/work_W610
export TMPDIR="$PWD/$d"
clang++ -O3 -std=c++17 -Wall -Wextra "$s/conditional.cpp" -o "$d/conditional"
"$d/conditional"
