#!/bin/sh
set -eu
w=scripts/work/W790
g=generated/work_W790
mkdir -p "$g" results/work/W790
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
# Avoid overload resolution picking std::bind in Apple's libc++.
sed 's/bind(/extend_layer(/g' scripts/work/W756/layer.cpp > "$g/layer.cpp"
for src in scripts/work/W756/dfs.cpp "$g/layer.cpp" "$w/segments.cpp" "$w/rows.cpp"
do
    c++ -O3 -std=c++17 -Wall -Wextra "$src" -o "$g/$(basename "$src" .cpp)"
done
