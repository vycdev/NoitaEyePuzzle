#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W785"
mkdir -p "$TMPDIR"
# Keep bulk draws and compiler outputs local, even on a fresh checkout.
if [ ! -e "$TMPDIR/.gitignore" ]; then
    echo '*' > "$TMPDIR/.gitignore"
fi
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic -dynamiclib scripts/work/W785/scan.cpp -o "$TMPDIR/scan.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic -dynamiclib scripts/work/W785/seed.cpp -o "$TMPDIR/seed.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic scripts/work/W785/conditional.cpp -o "$TMPDIR/conditional"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic -dynamiclib scripts/work/W785/necessity.cpp -o "$TMPDIR/necessity.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic -dynamiclib scripts/work/W785/paths.cpp -o "$TMPDIR/paths.dylib"
