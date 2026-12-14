#!/bin/sh
set -eu
d=scripts/work/W747
gen=generated/work_W747
mkdir -p "$gen" results/work/W747
export TMPDIR="$PWD/$gen" CLANG_MODULE_CACHE_PATH="$PWD/$gen/modules"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/solve.cpp" "$d/check.cpp" -o "$gen/solve"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/small.cpp" -o "$gen/small"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/table.cpp" -o "$gen/table"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/binary.cpp" -o "$gen/binary"
clang++ -O3 -Wall -Wextra -std=c++17 -DHIT "$d/binary.cpp" -o "$gen/hit"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/tapes.cpp" -o "$gen/tapes"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/graph.cpp" -o "$gen/graph"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/bound.cpp" -o "$gen/bound"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/degree.cpp" -o "$gen/degree"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/blocks.cpp" -o "$gen/blocks"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/choice.cpp" -o "$gen/choice"
clang++ -O3 -Wall -Wextra -std=c++17 -DARCS "$d/choice.cpp" -o "$gen/arcs"
clang++ -O3 -Wall -Wextra -std=c++17 -DARCS -DLONG_ARCS "$d/choice.cpp" -o "$gen/long"
clang++ -O3 -Wall -Wextra -std=c++17 -DHIT -DONE_WAY "$d/binary.cpp" -o "$gen/before"
clang++ -O3 -Wall -Wextra -std=c++17 -DHIT -DONE_WAY -DAFTER "$d/binary.cpp" -o "$gen/after"
clang++ -O3 -Wall -Wextra -std=c++17 "$d/price.cpp" -o "$gen/price"
