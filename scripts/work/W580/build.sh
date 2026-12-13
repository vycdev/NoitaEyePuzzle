set -eu
export TMPDIR="$PWD/generated/work_W580"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
clang++ -O3 -std=c++17 -shared -fPIC scripts/work/W580/scan.cpp -o "$TMPDIR/scan.so"
clang++ -O3 -std=c++17 -shared -fPIC scripts/work/W580/cuts.cpp -o "$TMPDIR/cuts.so"
clang++ -O3 -std=c++17 -shared -fPIC scripts/work/W580/post.cpp -o "$TMPDIR/post.so"
clang++ -O3 -std=c++17 -shared -fPIC scripts/work/W580/inverse.cpp -o "$TMPDIR/inverse.so"
clang++ -O3 -std=c++17 -shared -fPIC scripts/work/W580/replace.cpp -o "$TMPDIR/replace_fix.so"
