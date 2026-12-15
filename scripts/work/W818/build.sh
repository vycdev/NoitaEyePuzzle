set -eu
mkdir -p generated/work_W818 results/work/W818
export TMPDIR="$PWD/generated/work_W818" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W818/modules"
for route in reverse forward split single omit bits project switch rotate lengths distribution replay; do
    case "$route" in
        reverse|forward) source_dir=scripts/work/W800 ;;
        *) source_dir=scripts/work/W818 ;;
    esac
    clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared "$source_dir/$route.cpp" -o "$TMPDIR/$route.dylib"
done
