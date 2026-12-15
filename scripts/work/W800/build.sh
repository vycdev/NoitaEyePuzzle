set -eu
mkdir -p generated/work_W800 results/work/W800
export TMPDIR="$PWD/generated/work_W800"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
for route in reverse forward events slots; do
    clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared "scripts/work/W800/$route.cpp" -o "$TMPDIR/$route.dylib"
done
