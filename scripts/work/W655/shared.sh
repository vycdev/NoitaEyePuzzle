#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W655"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
s=scripts/work/W655
sed '/^int main()/,$d' "$s/blind.cpp" > "$TMPDIR/greedy.inc"
for name in corrected direct; do
    flag=
    if [ "$name" = direct ]; then flag=-DDIRECT; fi
    clang++ -O3 -std=c++17 $flag -I"$TMPDIR" -I"$s" "$s/shared.cpp" -o "$TMPDIR/shared-$name"
    python3 -B -c 'import hashlib; print(int(hashlib.sha256(b"W655|greedy|0").hexdigest(),16)%2**64)' | "$TMPDIR/shared-$name" > "$TMPDIR/shared_$name"
done
