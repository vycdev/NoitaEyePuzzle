#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W783"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
mkdir -p "$TMPDIR" results/work/W783
clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared scripts/work/W783/clock.cpp -o "$TMPDIR/clock.dylib"
clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared scripts/work/W783/replay.cpp -o "$TMPDIR/replay.dylib"
for name in orbit verify; do
    flags=""
    if [ "$name" = verify ]; then flags="-DVERIFY"; fi
    clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared $flags scripts/work/W783/orbit.cpp -o "$TMPDIR/$name.dylib"
done
clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared -DEXTRA scripts/work/W783/clock.cpp -o "$TMPDIR/orders.dylib"
for name in rank rankcheck; do
    flags=""
    if [ "$name" = rankcheck ]; then flags="-DVERIFY"; fi
    clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared $flags scripts/work/W783/fresh.cpp -o "$TMPDIR/$name.dylib"
done
