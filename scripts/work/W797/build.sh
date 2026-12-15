#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W797"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
mkdir -p "$TMPDIR" results/work/W797
for route in forward reverse; do
    flags=""
    if [ "$route" = reverse ]; then flags="-DVERIFY"; fi
    clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared $flags scripts/work/W797/pass.cpp -o "$TMPDIR/$route.dylib"
done
clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared scripts/work/W797/literal.cpp -o "$TMPDIR/literal.dylib"
