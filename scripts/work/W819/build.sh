#!/bin/sh
set -eu
d="$PWD/generated/work_W819"
mkdir -p "$d" results/work/W819
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/clang"
for name in scan seed; do
    clang++ -O3 -std=c++17 -dynamiclib scripts/work/W785/$name.cpp -o "$d/$name.dylib"
done
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/cards.cpp -o "$d/cards.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/index.cpp -o "$d/index.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/geometry.cpp -o "$d/geometry.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W783/clock.cpp scripts/work/W819/print.cpp -o "$d/clock.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/extra.cpp -o "$d/extra.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/short.cpp -o "$d/short.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/limit.cpp -o "$d/limit.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/scarcity.cpp -o "$d/scarcity.dylib"
clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib scripts/work/W819/join.cpp -o "$d/join.dylib"
