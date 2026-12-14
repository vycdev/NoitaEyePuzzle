#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W724" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W724/cache"
mkdir -p "$CLANG_MODULE_CACHE_PATH" results/work/W724
if test ! -f "$TMPDIR/.gitignore"; then
    printf '*\n' > "$TMPDIR/.gitignore"
fi
for name in "$@"; do
    clang++ -O3 -std=c++17 -Wall -Wextra -Wno-return-type scripts/work/W724/"$name".cpp -o generated/work_W724/"$name"
done
