set -eu
d="$PWD/generated/work_W616"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
trap 'rm -f "$d/counts"' EXIT
clang++ -std=c++17 -O3 scripts/work/W583/counts.cpp -o "$d/counts"
python3 -B scripts/work/W616/exposure.py
