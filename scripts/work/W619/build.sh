#!/bin/sh
set -eu
mkdir -p generated/work_W619 results/work/W619
export TMPDIR="$PWD/generated/work_W619"
clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W619/pairs.cpp -o generated/work_W619/pairs.so
clang++ -O3 -std=c++17 -fPIC -shared -fno-modules scripts/work/W619/replay.cpp -o generated/work_W619/replay.so
