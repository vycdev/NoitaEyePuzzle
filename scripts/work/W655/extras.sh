#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W655"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
s=scripts/work/W655
python3 -B "$s/checks.py"
clang++ -O3 -std=c++17 "$s/ambiguity.cpp" -o "$TMPDIR/ambiguity"
python3 -B "$s/ambiguity.py"
python3 -B "$s/trails.py"
for name in corrected direct; do
    flag=
    if [ "$name" = direct ]; then flag=-DDIRECT; fi
    clang++ -O3 -std=c++17 $flag "$s/blind.cpp" -o "$TMPDIR/blind-$name"
    python3 -B -c 'import hashlib; print(int(hashlib.sha256(b"W655|greedy|0").hexdigest(),16)%2**64)' | "$TMPDIR/blind-$name" > "$TMPDIR/blind_$name"
done
python3 -B "$s/verify_blind.py"
