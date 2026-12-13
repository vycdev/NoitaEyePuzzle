set -eu
export TMPDIR="$PWD/generated/work_W579" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W579/cache"
clang++ -O3 -std=c++17 scripts/work/W579/joint.cpp -o generated/work_W579/joint
python -B scripts/work/W579/joint.py
