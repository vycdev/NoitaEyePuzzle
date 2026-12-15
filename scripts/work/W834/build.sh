#!/bin/sh
set -eu
d="$PWD/generated/work_W834"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/cache"
# Isolate W804's solver. Apply the W834 split cap before entering any children.
sed -e 's/constexpr int N=256/constexpr int N=512/' -e '/^int main()/,$d' -e '/struct Search {/a\
    int limit834=2000000;
' -e '/if(trial){/a\
            if(!limit834--)throw Cap{};
' -e '/proof.push_back(best+1);/i\
        if(!limit834--)throw Cap{};
' scripts/work/W804/rows.cpp > "$d/difference.hpp"
clang++ -O3 -Wall -Wextra -std=c++17 -I"$d" scripts/work/W834/sums.cpp -o "$d/sums"
clang++ -O3 -Wall -Wextra -std=c++17 scripts/work/W834/word.cpp -o "$d/word"
clang++ -O3 -Wall -Wextra -std=c++17 -DSTRONG -I"$d" scripts/work/W834/sums.cpp -o "$d/strong"
sed -e '/^struct Compiled/,$d' -e '/proof.push_back(best+1);/i\
        if(!remaining834)throw Cap{};remaining834--;
' scripts/work/W816/biasrun.cpp > "$d/graph834.hpp"
clang++ -O3 -Wall -Wextra -std=c++17 -I"$d" -Iscripts/work/W816 scripts/work/W834/short.cpp -o "$d/short"

clang++ -O3 -Wall -Wextra -std=c++17 -DFAST -DANCHOR -DWEIGHTED -I"$d" -Iscripts/work/W804 scripts/work/W834/sums.cpp -o "$d/weighted"
clang++ -O3 -Wall -Wextra -std=c++17 -I"$d" -Iscripts/work/W816 scripts/work/W834/book.cpp -o "$d/book"
