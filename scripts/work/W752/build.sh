#!/bin/sh
set -eu
S=scripts/work/W752
G=generated/work_W752
mkdir -p "$G/cache" results/work/W752
if test ! -f "$G/.gitignore"; then printf '*\n' > "$G/.gitignore"; fi
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/cache"
# Isolate W724's hard-coded intermediate paths. All algorithmic code unchanged.
for name in domain.hpp physical.hpp pair.cpp paircheck.cpp propagate.cpp; do
    sed -e 's|generated/work_W724|generated/work_W752|g' -e 's|"../W700/history.cpp"|"history.cpp"|g' scripts/work/W724/"$name" > "$G/$name"
done
for name in "$@"; do
    case "$name" in
        rebuild) src=scripts/work/W724/rebuild.cpp;;
        pair|paircheck) src="$G/$name.cpp";;
        *) src="$S/$name.cpp";;
    esac
    clang++ -O3 -std=c++17 -Wall -Wextra -Wno-return-type -I"$G" -Iscripts/work/W745 -Iscripts/work/W700 "$src" -o "$G/$name"
done
