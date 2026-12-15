#!/bin/sh
set -eu
d="$PWD/generated/work_W808"
mkdir -p "$d"
if [ ! -e "$d/.gitignore" ]; then printf "%s\n" "*" > "$d/.gitignore"; fi
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
for tool in "$@"; do
    clang++ -O3 -std=c++17 -Wall -Wextra -pedantic "scripts/work/W808/$tool.cpp" -o "$d/$tool"
done
