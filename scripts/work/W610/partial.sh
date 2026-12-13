#!/bin/bash
set -euo pipefail
s=scripts/work/W610
d=generated/work_W610
export TMPDIR="$PWD/$d"
clang++ -O3 -std=c++17 -Wall -Wextra "$s/partial.cpp" -o "$d/partial"
clang++ -O3 -std=c++17 -Wall -Wextra -DW610_MEMO "$s/partial.cpp" -o "$d/memopart"
"$d/partial" tail 900 &
pid=$!
SECONDS=0
"$d/partial" resume 900
"$d/memopart" replay "$((900-SECONDS))"
wait "$pid"
