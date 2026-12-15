#!/bin/sh
set -eu
d="$PWD/generated/work_W816"
mkdir -p "$d" results/work/W816
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/cache"
clang++ -O3 -std=c++17 -DFAST -DANCHOR scripts/work/W804/rows.cpp -o "$d/rows"
clang++ -O3 -std=c++17 -Wall -Wextra scripts/work/W816/shared.cpp -o "$d/shared"
# Use W804's unmodified solver and proof interpreter, without its input loop.
sed '/^int main()/,$d' scripts/work/W804/rows.cpp > "$d/difference.hpp"
clang++ -O3 -std=c++17 -Wall -Wextra -I"$d" scripts/work/W816/scan.cpp -o "$d/scan"
clang++ -O3 -std=c++17 scripts/work/W804/rows.cpp -o "$d/plain"
clang++ -O3 -std=c++17 -DFAST -DANCHOR -I"$d" -Iscripts/work/W804 scripts/work/W816/scan.cpp -o "$d/weighted"
clang++ -O3 -std=c++17 -DCACHE -I"$d" scripts/work/W816/scan.cpp -o "$d/phases"
clang++ -O3 -std=c++17 -I"$d" scripts/work/W816/bias.cpp -o "$d/bias"
clang++ -O3 -std=c++17 -I"$d" scripts/work/W816/biasrun.cpp -o "$d/biasrun"
clang++ -O3 -std=c++17 -DOPEN_PAIR -I"$d" scripts/work/W816/bias.cpp -o "$d/initial"
clang++ -O3 -std=c++17 -DOPEN_PAIR -I"$d" scripts/work/W816/biasrun.cpp -o "$d/initialrun"
clang++ -O3 -std=c++17 -DOPEN_PAIR -DQUICK -I"$d" scripts/work/W816/biasrun.cpp -o "$d/quick"
clang++ -O3 -std=c++17 -I"$d" scripts/work/W816/delays.cpp -o "$d/delays"
sed '/^int main()/,$d' scripts/work/W816/shared.cpp > "$d/signed.hpp"
clang++ -O3 -std=c++17 -I"$d" scripts/work/W816/finite.cpp -o "$d/finite"
clang++ -O3 -std=c++17 -DSQUARE -I"$d" scripts/work/W816/finite.cpp -o "$d/square"
