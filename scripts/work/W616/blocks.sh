set -eu
d="$PWD/generated/work_W616"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
trap 'rm -f "$d/blocks"' EXIT
clang++ -std=c++17 -O3 scripts/work/W616/blocks.cpp -o "$d/blocks"
python3 -B scripts/work/W616/blocks.py
