set -eu
d=generated/work_W601
mkdir -p "$d/cache" results/work/W601
export TMPDIR="$PWD/$d" CLANG_MODULE_CACHE_PATH="$PWD/$d/cache"
compile_w601() {
    if [ -x /Library/Developer/CommandLineTools/usr/bin/clang++ ]; then
        /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk "$@"
    else
        clang++ "$@"
    fi
}
sed '/^struct Totals/,$d' scripts/work/W596/distance.cpp > "$d/graph.h"
compile_w601 -O3 -std=c++17 -I"$d" scripts/work/W601/gaps.cpp -o "$d/gaps"
compile_w601 -O3 -std=c++17 scripts/work/W601/compact.cpp -o "$d/compact"
compile_w601 -O3 -std=c++17 scripts/work/W601/verify.cpp -o "$d/verify"
sed '/^int main/,$d' scripts/work/W601/compact.cpp > "$d/search.h"
compile_w601 -O3 -std=c++17 -I"$d" scripts/work/W601/train.cpp -o "$d/train"
compile_w601 -O3 -std=c++17 scripts/work/W601/conditional.cpp -o "$d/conditional"
compile_w601 -O3 -std=c++17 scripts/work/W601/second.cpp -o "$d/second"
compile_w601 -O3 -std=c++17 scripts/work/W601/power.cpp -o "$d/power"
compile_w601 -O3 -std=c++17 scripts/work/W601/links.cpp -o "$d/links"
compile_w601 -O3 -std=c++17 -I"$d" scripts/work/W601/joint.cpp -o "$d/joint"
compile_w601 -O3 -std=c++17 -I"$d" scripts/work/W601/joint_check.cpp -o "$d/joint_check"
