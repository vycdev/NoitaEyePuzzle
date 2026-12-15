#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W805"
mkdir -p "$TMPDIR"
if [ ! -e "$TMPDIR/.gitignore" ]; then
  printf '*\n' > "$TMPDIR/.gitignore"
fi
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
for src in W785/scan W785/seed W805/intervals W805/alternative W805/dominance W805/nc W805/single; do
  clang++ -O3 -std=c++17 -Wall -Wextra -pedantic -shared -fPIC "scripts/work/$src.cpp" -o "$TMPDIR/${src##*/}.dylib"
done
