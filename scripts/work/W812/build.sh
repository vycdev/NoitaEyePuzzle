#!/bin/sh
set -eu
mkdir -p generated/work_W812
export TMPDIR="$PWD/generated/work_W812"
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/index.cpp scripts/work/W812/clocks.cpp -o generated/work_W812/columns.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/direct.cpp -o generated/work_W812/direct.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/distance.cpp -o generated/work_W812/distance.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/joint.cpp -o generated/work_W812/joint.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/windows.cpp -o generated/work_W812/windows.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/alignment.cpp -o generated/work_W812/alignment.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/letters.cpp -o generated/work_W812/letters.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/block.cpp -o generated/work_W812/block.so
clang++ -O3 -std=c++17 -Wall -Wextra -shared -fPIC scripts/work/W812/shared_block.cpp -o generated/work_W812/shared_block.so
