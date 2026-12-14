#!/bin/bash
# build.sh PATCHED OUT SEED TURNS NULL [targets...]
set -euo pipefail
PT=$1; OUT=$2; SEED=$3; TURNS=$4; NUL=$5; shift 5
mkdir -p "$OUT"; pids=()
for name in "$@"; do
  case "$name" in
    rebuild|pair|paircheck) src="$PT/scripts/work/W724/$name.cpp";;
    *) src="$PT/scripts/work/W745/$name.cpp";;
  esac
  g++ -O3 -std=c++17 -w -include memory -DW745N_SEED=${SEED}LL -DW745N_TURNS=$TURNS -DW745N_NULL=$NUL \
      -I"$PT/scripts/work/W724" -I"$PT/scripts/work/W700" -I"$PT/scripts/work/W745" "$src" -o "$OUT/$name" & pids+=($!)
done
for p in "${pids[@]}"; do wait $p; done
