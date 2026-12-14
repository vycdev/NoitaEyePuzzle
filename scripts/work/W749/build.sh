#!/bin/sh
set -eu
src=scripts/work/W749
export TMPDIR="$PWD/generated/work_W749"
mkdir -p "$TMPDIR/modules" results/work/W749
for name in "$@"; do
    case "$name" in
      physical) source=events; flag=-DW749_PHYSICAL ;;
      edit_*) source=${name#edit_}; flag=-DW749_EDIT ;;
      *) source=$name; flag= ;;
    esac
    clang++ -std=c++17 -Wall -Wextra -O3 $flag -fmodules-cache-path="$TMPDIR/modules" "$src/$source.cpp" -o "$TMPDIR/$name"
done
