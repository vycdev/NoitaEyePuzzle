#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W827"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
mkdir -p "$TMPDIR" results/work/W827
build_w827(){
  clang++ -std=c++17 -O3 -Wall -Wextra -dynamiclib "$1" -o "$TMPDIR/$2.dylib"
}
build_w827 scripts/work/W814/sparse.cpp sparse
build_w827 scripts/work/W827/chron.cpp chron
if test -f scripts/work/W827/repair.cpp; then build_w827 scripts/work/W827/repair.cpp repair; fi
build_w827 scripts/work/W827/front.cpp front
build_w827 scripts/work/W827/cover.cpp cover
clang++ -std=c++17 -DCONDITION -Wall -Wextra -O3 -dynamiclib scripts/work/W827/repair.cpp -o "$TMPDIR/conditional.dylib"
clang++ -std=c++17 -DDUAL -Wall -Wextra -O3 -dynamiclib scripts/work/W827/cover.cpp -o "$TMPDIR/dual.dylib"
clang++ -std=c++17 -DCONDITION -DLAST -Wall -Wextra -O3 -dynamiclib scripts/work/W827/repair.cpp -o "$TMPDIR/last.dylib"
clang++ -std=c++17 -DTERMINAL -Wall -Wextra -O3 -dynamiclib scripts/work/W827/front.cpp -o "$TMPDIR/tie.dylib"
clang++ -std=c++17 -DTERMINAL -DOVERLAP -Wall -Wextra -O3 -dynamiclib scripts/work/W827/front.cpp -o "$TMPDIR/overlap.dylib"
