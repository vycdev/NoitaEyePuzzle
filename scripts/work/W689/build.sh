#!/bin/sh
set -eu
g="$PWD/generated/work_W689"
mkdir -p "$g" results/work/W689
export TMPDIR="$g" CLANG_MODULE_CACHE_PATH="$g/clang"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off -fPIC -shared scripts/work/W689/physical.cpp -o "$g/physical.dylib"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off scripts/work/W689/proof.cpp -o "$g/proof"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off -fPIC -shared scripts/work/W689/stress.cpp -o "$g/stress.dylib"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off scripts/work/W689/shared.cpp -o "$g/shared"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off -fPIC -shared scripts/work/W689/probe.cpp -o "$g/probe.dylib"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off scripts/work/W689/tight.cpp -o "$g/tight"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off -fPIC -shared scripts/work/W689/limits.cpp -o "$g/limits.dylib"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off scripts/work/W689/reinforce.cpp -o "$g/reinforce"
clang++ -O3 -std=c++17 -fno-fast-math -ffp-contract=off scripts/work/W689/residual.cpp -o "$g/residual"
