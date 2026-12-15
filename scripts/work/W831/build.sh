set -eu
mkdir -p generated/work_W831 results/work/W831
export TMPDIR="$PWD/generated/work_W831" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W831/modules"
for route in reverse forward slots split single omit bits calendar proof wider errors interval depart windows trim gaps free null; do
    case "$route" in
        reverse|forward|slots) source_dir=scripts/work/W800 ;;
        split|bits|single|omit) source_dir=scripts/work/W818 ;;
        *) source_dir=scripts/work/W831 ;;
    esac
    clang++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared "$source_dir/$route.cpp" -o "$TMPDIR/tmp-$route.dylib"
    mv "$TMPDIR/tmp-$route.dylib" "$TMPDIR/$route.dylib"
done
clang++ -std=c++17 -O3 -Wall -Wextra -Werror scripts/work/W831/certificate.cpp -o "$TMPDIR/certificate"
