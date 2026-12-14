#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W655"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
s=scripts/work/W655
python3 -B "$s/penalty.py" prepare > "$TMPDIR/thresholds"
clang++ -O3 -std=c++17 "$s/penalty.cpp" -o "$TMPDIR/penalty"
"$TMPDIR/penalty" < "$TMPDIR/penalty-input" > "$TMPDIR/penalty-output" 2> "$TMPDIR/penalty-cpu"
python3 -B "$s/penalty.py" verify
