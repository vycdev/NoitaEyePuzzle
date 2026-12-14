#!/bin/sh
set -eu
mkdir -p generated/work_W732 results/work/W732
export TMPDIR="$PWD/generated/work_W732" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W732/modules"
for prog in orbit boundary graph thirds offset pauses groups slips; do
  clang++ -O3 -std=c++17 -Wall -Wextra "scripts/work/W732/$prog.cpp" -o "generated/work_W732/$prog"
done
clang++ -O3 -std=c++17 -Wall -Wextra -DREORDER scripts/work/W732/orbit.cpp -o generated/work_W732/permute
