set -eu
d="$PWD/generated/work_W616"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
trap 'rm -f "$d/power"' EXIT
clang++ -std=c++17 -O3 scripts/work/W616/power.cpp -o "$d/power"
python3 -B scripts/work/W616/power.py
